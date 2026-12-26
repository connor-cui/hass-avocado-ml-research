"""Run the study's exact-method steps: python evaluate.py map|search|schedules|sensitivity|compare|mcmc|real [workers]."""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import numpy as np

import exact as E
import ripening as R

RESULTS = R.HERE / "results"
PRIMARY = (0, 3, 6)


def read(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def write(name, data):
    (RESULTS / f"{name}.json").write_text(json.dumps(data, indent=1))


def run_schedules(ref, test, schedules, batches=None):
    """Gain, widths and effective sample size for each batch and schedule. A schedule may differ between batches."""
    n = len(test["readings"]) if batches is None else batches
    out = {}
    for name, days in schedules.items():
        per_batch = days if isinstance(days, np.ndarray) and days.ndim == 2 else [days] * n
        s = [ref.summarise(test["readings"][m], test["clean"][m], per_batch[m]) for m in range(n)]
        out[f"{name}|gain"] = np.array([x["gain"] for x in s])
        out[f"{name}|width"] = np.array([x["width"] for x in s])
        out[f"{name}|ess"] = np.array([x["ess"] for x in s])
        out[f"{name}|covered"] = np.array([(x["quantiles"][:, 0] <= th) & (th <= x["quantiles"][:, 2])
                                           for x, th in zip(s, test["theta"])])
    return out


def map_days(k):
    ref, test = E.Reference(k), E.load("map", k)
    out = run_schedules(ref, test, {str(d): (d,) for d in range(26)})
    np.savez(RESULTS / f"map_{k}.npz", gain=np.stack([out[f"{d}|gain"] for d in range(26)], 1),
             width=np.stack([out[f"{d}|width"] for d in range(26)], 1) / ref.prior_width,
             clean=test["clean"], theta=test["theta"])


def search(k):
    started = time.time()
    gains = E.triple_gains(k)
    seconds = time.time() - started
    mean = gains.mean(0)
    order = np.argsort(-mean)[:20]
    best = tuple(int(d) for d in E.TRIPLES[order[0]])
    grown = E.grow(E.Reference(k), k, best, 6)
    started = time.time()
    local, averaged = E.fisher_schedules(k)
    np.save(RESULTS / f"exact_gain_{k}.npy", mean)
    write(f"search_{k}", dict(best=best, gain=float(mean[order[0]]), top20=E.TRIPLES[order].tolist(),
                              grown={n: s for n, s in grown.items()}, fisher_published=local, fisher_averaged=averaged,
                              seconds=seconds, fisher_seconds=time.time() - started))


def schedules_for(k):
    found, network = read(f"search_{k}"), read("network_search")[str(k)]
    T = R.CONDITIONS[k][0]
    out = dict(published=R.PUBLISHED_DAYS[T], exact=found["best"], network=network["best"], even=R.EVEN_DAYS[T],
               fisher_published=found["fisher_published"], fisher_averaged=found["fisher_averaged"], every_day=range(26))
    out.update({f"grown_{n}": s for n, s in found["grown"].items() if int(n) > 3})
    return {name: tuple(int(d) for d in days) for name, days in out.items()}


def schedules(k):
    ref, test = E.Reference(k), E.load("evaluate", k)
    chosen = schedules_for(k)
    chosen["random"] = E.TRIPLES[np.random.default_rng([8, k]).integers(0, len(E.TRIPLES), len(test["readings"]))]
    np.savez(RESULTS / f"schedules_{k}.npz", prior_width=ref.prior_width, theta=test["theta"],
             **run_schedules(ref, test, chosen))


VARIANTS = {"prior_sd_0.5": dict(prior_sd=0.5), "noise_0.1": dict(sigma=0.1), "noise_0.5": dict(sigma=0.5)}


def sensitivity(k):
    out = {}
    chosen = {name: s for name, s in schedules_for(k).items() if name in ("published", "network", "exact", "every_day")}
    for name, setting in VARIANTS.items():
        mean = E.triple_gains(k, **setting).mean(0)
        best = tuple(int(d) for d in E.TRIPLES[mean.argmax()])
        test = E.load("evaluate", k, setting.get("prior_sd", 1.0))
        if "sigma" in setting:
            test["readings"] = R.add_noise(test["clean"], np.random.default_rng([9, k]), setting["sigma"])
        ref = E.Reference(k, **setting)
        r = run_schedules(ref, test, {**chosen, "best_here": best}, batches=300)
        np.savez(RESULTS / f"sensitivity_{name}_{k}.npz", prior_width=ref.prior_width, **r)
        out[name] = dict(best=best)
    write(f"sensitivity_{k}", out)


def compare(k):
    c = read("network_test")["comparison"]
    ref, test, out = E.Reference(k), E.load("network_test", k), []
    for i in np.flatnonzero(np.array(c["condition"]) == k):
        s = ref.summarise(test["readings"][c["row"][i]], test["clean"][c["row"][i]], c["days"][i])
        out.append(dict(index=int(i), ess=s["ess"], exact=s["quantiles"].tolist()))
    write(f"compare_{k}", out)


MCMC_CASES = ((0, 0, "published"), (3, 1, "exact"), (6, 2, "published"), (6, 3, "exact"))


def mcmc(case, walkers=800, steps=700, burn=250):
    """Affine-invariant ensemble sampler (Goodman and Weare 2010) started from the prior."""
    k, m, name = MCMC_CASES[case]
    T_C, supply = R.CONDITIONS[k]
    days = list(schedules_for(k)[name])
    test, rng = E.load("evaluate", k), np.random.default_rng([10, case])
    reading, table = test["readings"][m][days], R.Likelihood(len(days))

    def log_post(theta):
        d = theta - R.PUBLISHED
        inside = (np.abs(d) < 3).all(1)
        out = np.full(len(theta), -np.inf)
        clean = R.log_reading(R.efflux(theta[inside], T_C, supply, days=days))
        out[inside] = table(((clean - reading) ** 2).sum(1)) - 0.5 * (d[inside] ** 2).sum(1)
        return out

    x = R.draw_prior(walkers, rng)
    lp, kept, accepted = log_post(x), [], []
    half = walkers // 2
    for step in range(steps):
        for own, other in ((slice(0, half), slice(half, None)), (slice(half, None), slice(0, half))):
            z = (1 + rng.random(half)) ** 2 / 2
            anchor = x[other][rng.integers(0, half, half)]
            proposal = anchor + z[:, None] * (x[own] - anchor)
            new = log_post(proposal)
            ok = np.log(rng.random(half)) < 3 * np.log(z) + new - lp[own]
            x[own] = np.where(ok[:, None], proposal, x[own])
            lp[own] = np.where(ok, new, lp[own])
            accepted.append(ok.mean())
        if step >= burn:
            kept.append(x.copy())
    chain = np.array(kept)
    parts = np.array_split(chain, 4)
    q = np.quantile(chain.reshape(-1, 4), E.QUANTILES, axis=0).T
    s = E.Reference(k).summarise(test["readings"][m], test["clean"][m], days)
    write(f"mcmc_{case}", dict(condition=R.CONDITIONS[k], batch=m, days=days, acceptance=float(np.mean(accepted)),
                               mcmc=q.tolist(), exact=s["quantiles"].tolist(), ess=s["ess"],
                               medians_by_quarter=[np.median(p.reshape(-1, 4), 0).tolist() for p in parts]))


def recommended(T, supply):
    k = R.CONDITIONS.index((T, min(R.SUPPLIES, key=lambda s: abs(s - supply))))
    return {name: schedules_for(k)[name] for name in ("network", "exact", "fisher_averaged")}


SUPPLY = {"GWA18-T01": 0, "GWA18-T02": 1, "GWA18-T03": 10, "GWA18-T04": 0, "GWA18-T05": 1, "GWA18-T06": 10,
          "GWA18-T08": 1, "GWA18-T09": 10, "GWA18-T10": 0.06, "GWA18-T11": 0.06}


def real(b, draws=200_000):
    """Posterior from every set of three readings of one published batch against the posterior from all of them."""
    bar = R.barrels.load()[b]
    theta = R.draw_prior(draws, np.random.default_rng([12, b]))
    clean = np.concatenate([R.log_reading(R.efflux(part, bar["T_C"], gas=(bar["gas_days"], bar["gas_mol"]),
                                                   days=bar["days"])) for part in np.array_split(theta, draws // 5000)])
    y, order = R.log_reading(bar["efflux"]), np.argsort(theta, axis=0)

    def posterior(columns):
        logw = R.Likelihood(len(columns))(((clean[:, columns] - y[columns]) ** 2).sum(1))
        w = np.exp(logw - logw.max())
        w /= w.sum()
        q = [R.weighted_quantiles(theta[order[:, p], p], w[order[:, p]], E.QUANTILES) for p in range(4)]
        return w, np.array(q)

    full, q_full = posterior(list(range(len(y))))
    sets = [list(c) for c in combinations(range(len(y)), 3)]
    rows = []
    for c in sets:
        w, q = posterior(c)
        use = full > 0
        rows.append(dict(days=bar["days"][c].tolist(), quantiles=q.tolist(),
                         divergence=float((full[use] * np.log(full[use] / np.maximum(w[use], 1e-300))).sum())))
    choice = {}
    for name, days in recommended(bar["T_C"], SUPPLY[bar["barrel"]]).items():
        gap = [sum(abs(a - d) for a, d in zip(sorted(r["days"]), sorted(days))) for r in rows]
        choice[name] = dict(days=days, sets=np.flatnonzero(np.isclose(gap, min(gap))).tolist())
    write(f"real_{b}", dict(barrel=bar["barrel"], T_C=bar["T_C"], supply=SUPPLY[bar["barrel"]], gas=bar["variant"],
                            days=bar["days"].tolist(), ess=float(1 / (full ** 2).sum()), quantiles=q_full.tolist(),
                            sets=rows, choice=choice))


STEPS = {"map": (map_days, range(9)), "search": (search, range(9)), "schedules": (schedules, range(9)),
         "sensitivity": (sensitivity, PRIMARY), "compare": (compare, range(9)), "mcmc": (mcmc, range(4)),
         "real": (real, range(10))}

if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    step, jobs = STEPS[sys.argv[1]]
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as pool:
        for job in [(j, pool.submit(step, j)) for j in jobs]:
            started = time.time()
            job[1].result()
            print(sys.argv[1], job[0], "done", f"{time.time() - started:.0f} s", flush=True)
