"""Turn the saved results into the verdicts declared in PROTOCOL.md: python summary.py"""
from __future__ import annotations

import json

import numpy as np

import ripening as R

RESULTS = R.HERE / "results"
PRIMARY = {5: 0, 10: 3, 20: 6}
RATE, FRACTION, DIFFUSION = 2, 3, 1
PHASES = ("before the rise", "rise", "peak", "decline")
BOOT = 2000


def read(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def phase_of_days(clean):
    """Phase index of days 0 to 25 for one batch, or None if ethylene never doubles."""
    e = np.exp(clean.astype(float)) - R.barrels.OFFSET
    top = int(e.argmax())
    low_day = int(e[:top + 1].argmin())
    low, high = e[low_day], e[top]
    if high < 2 * low or top == 0:
        return None
    start = next(d for d in range(low_day, top + 1) if e[d] >= low + 0.1 * (high - low))
    phase = np.where(R.DAYS < start, 0, 1)
    if top == 25:
        return phase
    near = np.flatnonzero(e >= 0.9 * high)
    phase[(R.DAYS >= near[0]) & (R.DAYS <= near[-1])] = 2
    phase[R.DAYS > near[-1]] = 3
    return phase


def interval(samples):
    return np.quantile(samples, [0.025, 0.975]).tolist()


def boot_rows(n, seed):
    return np.random.default_rng([31, seed]).integers(0, n, (BOOT, n))


def information_map(k):
    data = np.load(RESULTS / f"map_{k}.npz")
    narrowing = 1 - data["width"]
    phases = [phase_of_days(c) for c in data["clean"]]
    by_phase = np.full((len(phases), 4, 4), np.nan)
    for m, phase in enumerate(phases):
        if phase is not None:
            for i in range(4):
                if (phase == i).any():
                    by_phase[m, i] = narrowing[m, phase == i].mean(0)
    rows = boot_rows(len(phases), k)
    drawn = np.nanmean(by_phase[rows], axis=1)
    mean = np.nanmean(by_phase, axis=0)
    rise = {}
    for p in (RATE, FRACTION):
        gaps = {PHASES[i]: interval(drawn[:, 1, p] - drawn[:, i, p]) for i in (0, 2, 3)}
        rise[R.NAMES[p]] = dict(rise_minus=gaps, supported=all(g[0] > 0 for g in gaps.values()))
    gain = data["gain"]
    return dict(no_rise=sum(p is None for p in phases),
                batches_with_phase=[int(np.isfinite(by_phase[:, i, 0]).sum()) for i in range(4)],
                narrowing_by_phase={n: dict(zip(PHASES, mean[:, p].tolist())) for p, n in enumerate(R.NAMES)},
                rise=rise, gain_by_day=gain.mean(0).tolist(), narrowing_by_day=narrowing.mean(0).tolist()), gain[rows].mean(1)


def window(drawn):
    positive = np.maximum(drawn, 0)
    return (positive * R.DAYS).sum(1) / positive.sum(1), (drawn >= 0.8 * drawn.max(1, keepdims=True)).sum(1)


def log_ratio(data, name, other="published"):
    return np.log(data[f"{name}|width"] / data[f"{other}|width"]).mean(1)


def ratio_summary(values, seed):
    drawn = values[boot_rows(len(values), seed)].mean(1)
    low, high = np.exp(interval(drawn))
    verdict = "supported" if high <= 1.10 else "rejected" if low > 1.10 else "undecided"
    return dict(ratio=float(np.exp(values.mean())), ci95=[float(low), float(high)], verdict=verdict)


def schedule_table(k):
    from evaluate import schedules_for
    data = np.load(RESULTS / f"schedules_{k}.npz")
    names = [f.split("|")[0] for f in data.files if f.endswith("|gain")]
    chosen, rows = schedules_for(k), boot_rows(len(data["published|gain"]), 100 + k)
    out = {}
    for name in names:
        gain, width = data[f"{name}|gain"], data[f"{name}|width"]
        out[name] = dict(days=chosen.get(name), gain=float(gain.mean()), gain_ci95=interval(gain[rows].mean(1)),
                         width_vs_published=ratio_summary(log_ratio(data, name), 200 + k),
                         width_vs_published_by_parameter=np.exp(np.log(width / data["published|width"]).mean(0)).tolist(),
                         width_vs_prior=np.exp(np.log(width / data["prior_width"]).mean(0)).tolist(),
                         coverage90=data[f"{name}|covered"].mean(0).tolist(),
                         low_ess=int((data[f"{name}|ess"] < 200).sum()))
    pair = {}
    for a, b in (("network", "exact"), ("network", "fisher_averaged"), ("network", "fisher_published"),
                 ("network", "even"), ("network", "random"), ("exact", "fisher_averaged")):
        ga, gb = data[f"{a}|gain"], data[f"{b}|gain"]
        pair[f"{a} / {b}"] = dict(gain_ratio=float(ga.mean() / gb.mean()),
                                  ci95=interval(ga[rows].mean(1) / gb[rows].mean(1)))
    return dict(schedules=out, information_kept=pair)


def network_checks():
    test = read("network_test")
    c, exact = test["comparison"], {}
    for k in range(9):
        exact.update({r["index"]: r for r in read(f"compare_{k}")})
    gap = np.array([np.array(c["quantiles"][i])[:, 1] - np.array(exact[i]["exact"])[:, 1] for i in range(300)])
    width = np.array([np.diff(np.array(c["quantiles"][i])[:, [0, 2]])[:, 0] /
                      np.diff(np.array(exact[i]["exact"])[:, [0, 2]])[:, 0] for i in range(300)])
    return dict(coverage=test["coverage"], rank_chi2=test["rank_chi2_10bins"], ms_per_posterior=test["ms_per_posterior"],
                calibrated=all(0.85 <= v <= 0.95 for v in test["coverage"]["0.9"]),
                medians_within_0_3=float((np.abs(gap) <= 0.3).mean()),
                medians_within_0_3_by_parameter=(np.abs(gap) <= 0.3).mean(0).tolist(),
                width_ratio_median=np.median(width, 0).tolist(), low_ess=sum(exact[i]["ess"] < 200 for i in range(300)))


def real_batches():
    rows, chance = [], {}
    for b in range(10):
        r = read(f"real_{b}")
        d = np.array([s["divergence"] for s in r["sets"]])
        percentile = np.array([((d < x).sum() + ((d == x).sum() - 1) / 2) / max(len(d) - 1, 1) * 100 for x in d])
        full = np.array(r["quantiles"])
        row = dict(barrel=r["barrel"], T_C=r["T_C"], supply=r["supply"], readings=len(r["days"]), ess=r["ess"])
        for name, choice in r["choice"].items():
            picked = choice["sets"]
            q = np.array([r["sets"][i]["quantiles"] for i in picked]).mean(0)
            row[name] = dict(days=[r["sets"][i]["days"] for i in picked], percentile=float(percentile[picked].mean()),
                             divergence=float(d[picked].mean()),
                             width_ratio=float(np.exp(np.log((q[:, 2] - q[:, 0]) / (full[:, 2] - full[:, 0])).mean())),
                             median_shift=(q[:, 1] - full[:, 1]).tolist())
        rows.append(row)
        chance[b] = percentile
    rng = np.random.default_rng(37)
    null = np.mean([chance[b][rng.integers(0, len(chance[b]), 100_000)] for b in range(10)], axis=0)
    out = {}
    for name in ("network", "exact", "fisher_averaged"):
        mean = float(np.mean([r[name]["percentile"] for r in rows]))
        out[name] = dict(mean_percentile=mean, p=float((np.sum(null <= mean) + 1) / 100_001),
                         width_ratio=float(np.exp(np.mean([np.log(r[name]["width_ratio"]) for r in rows]))))
    return dict(batches=rows, overall=out)


def sensitivity():
    out = {}
    for T, k in PRIMARY.items():
        for name, setting in read(f"sensitivity_{k}").items():
            data = np.load(RESULTS / f"sensitivity_{name}_{k}.npz")
            out[f"{T} C, {name}"] = dict(best=setting["best"], network_width_vs_published=ratio_summary(
                log_ratio(data, "network"), 300 + k), network_information_of_best=float(
                data["network|gain"].mean() / data["best_here|gain"].mean()))
    return out


def main():
    maps, drawn, tables = {}, {}, {}
    for k, condition in enumerate(R.CONDITIONS):
        label = f"{condition[0]} C, {condition[1]:g} ppm"
        maps[label], drawn[k] = information_map(k)
        tables[label] = schedule_table(k)
    clean_air = {T: f"{T} C, 0 ppm" for T in PRIMARY}
    h1 = {T: all(v["supported"] for v in maps[label]["rise"].values()) for T, label in clean_air.items()}
    centre, length = zip(*(window(drawn[PRIMARY[T]]) for T in (5, 20)))
    later, longer = centre[0] - centre[1], length[0] - length[1]
    best = {T: tables[label]["schedules"] for T, label in clean_air.items()}
    left = {T: dict(best_three=best[T]["exact"]["width_vs_prior"][DIFFUSION],
                    every_day=best[T]["every_day"]["width_vs_prior"][DIFFUSION]) for T in PRIMARY}
    h4 = {T: {name: best[T][name]["width_vs_published"] for name in ("network", "exact")} for T in PRIMARY}
    needed = {T: next((n for n, name in ((3, "exact"), (4, "grown_4"), (5, "grown_5"), (6, "grown_6"))
                       if best[T][name]["width_vs_published"]["verdict"] == "supported"), None) for T in PRIMARY}
    network = network_checks()
    kept = {T: tables[label]["information_kept"]["network / exact"] for T, label in clean_air.items()}
    verdicts = dict(
        H1=dict(by_temperature=h1, supported=sum(h1.values()) >= 2),
        H2=dict(days_later=[float(later.mean()), interval(later)], days_longer=[float(longer.mean()), interval(longer)],
                supported=bool(interval(later)[0] > 0 and interval(longer)[0] > 0)),
        H3=dict(diffusion_width_vs_prior=left, supported=all(v["best_three"] >= 0.8 for v in left.values())),
        H4=dict(by_temperature=h4, readings_needed=needed),
        H5=dict(calibrated=network["calibrated"], information_kept=kept,
                supported=network["calibrated"] and all(v["gain_ratio"] >= 0.95 for v in kept.values())))
    (RESULTS / "summary.json").write_text(json.dumps(dict(
        verdicts=verdicts, network=network, information_map=maps, schedules=tables, real_batches=real_batches(),
        sensitivity=sensitivity()), indent=1))
    print(json.dumps(verdicts, indent=1))


if __name__ == "__main__":
    main()
