"""Run the preregistered study (protocol.json). Usage, from this folder:

    python run_study.py loso        # Test A: leave-one-series-out forecasting, k = 1, 2, 3
    python run_study.py loro        # Test B: within-series leave-one-reading-out
    python run_study.py full        # full-data calibrations: parameters, shrinkage, identifiability
    python run_study.py supplement  # secondary: add the five Ustun cultivars (assumed 20 C)
    python run_study.py parity      # emulator-MCMC vs exact-ODE-MCMC on the cherry series
    python run_study.py all

Results go to results/. Nothing here edits the protected notebooks or the master data.
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import baselines as B
import bayes
import common as C
import emulator

OUT = C.HERE / "results"
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
SEED = 20261125
Z80 = 0.2


RERUN = dict(gibbs_iterations=150_000, gibbs_burn_in=30_000, thin=25)
RERUN_SEED_OFFSET = 5000


def _fails(res):
    return (res["rhat_max"] > C.PROTOCOL["mcmc"]["rhat_target"]) or (res["ess_fraction"] < 0.10)


def calibrate_rule(prob, seed):
    """Protocol amendment 3, applied to every fit in every stage (amendment 4): a fit failing
    R-hat <= 1.05 or exact-ODE efficiency >= 0.10 is rerun once with 150,000 iterations and seed + 5000;
    the rerun replaces it; a fit still failing is kept and flagged (converged = False)."""
    res = bayes.calibrate(prob, seed)
    res["rerun"] = False
    if _fails(res):
        saved = dict(C.PROTOCOL["mcmc"])
        C.PROTOCOL["mcmc"].update(RERUN)
        try:
            res = bayes.calibrate(prob, seed + RERUN_SEED_OFFSET)
        finally:
            C.PROTOCOL["mcmc"].clear()
            C.PROTOCOL["mcmc"].update(saved)
        res["rerun"] = True
    res["converged"] = not _fails(res)
    return res


def score_rows(series, score_idx, pred, model, fold, extra=None):
    ly = C.log_y(series["y"][score_idx])
    rows = []
    for j, i in enumerate(score_idx):
        lo, hi = pred["lo80"][j], pred["hi80"][j]
        has_int = np.isfinite(lo) and np.isfinite(hi)
        isc = ((hi - lo) + (2 / Z80) * max(lo - ly[j], 0) + (2 / Z80) * max(ly[j] - hi, 0)) if has_int else np.nan
        rows.append(dict(
            fold=fold, model=model, series=C.short(series), series_id=series["id"],
            day=float(series["days"][i]), observed=float(series["y"][i]),
            predicted=float(np.exp(pred["median"][j]) - C.OFFSET),
            abs_log_error=float(abs(pred["median"][j] - ly[j])),
            abs_error_uL_kg_h=float(abs(np.exp(pred["median"][j]) - C.OFFSET - series["y"][i])),
            lo80=float(np.exp(lo) - C.OFFSET) if has_int else np.nan,
            hi80=float(np.exp(hi) - C.OFFSET) if has_int else np.nan,
            covered80=(bool(lo <= ly[j] <= hi) if has_int else np.nan),
            interval_score=isc, **(extra or {})))
    return rows


def diag_row(fold, model, series, res, extra=None):
    row = dict(fold=fold, model=model, series=C.short(series), walkers=res["walkers"],
               acceptance=res["acceptance"], rhat_max=res["rhat_max"],
               ode_importance_ess=res["ess"], ode_importance_efficiency=res["ess_fraction"],
               mcmc_seconds=res["mcmc_seconds"], correction_seconds=res["correction_seconds"],
               rerun=res.get("rerun", False), converged=res.get("converged", True))
    row.update(extra or {})      # extra may override 'series' (e.g. "Ustun x5")
    return row


# ----------------------------------------------------------------------------- Test A

def _apply_mcmc(args):
    # Optional last element: MCMC overrides for the protocol amendment 3 convergence rerun.
    if isinstance(args[-1], dict):
        C.PROTOCOL["mcmc"].update(args[-1])


def loso_task(args):
    held_index, k, all_series, tau_scale, models, seed = args[:6]
    _apply_mcmc(args)
    net = emulator.load()
    held = all_series[held_index]
    train = [s for i, s in enumerate(all_series) if i != held_index]
    score_idx = np.arange(min(k, len(held["y"])), len(held["y"]))
    fold = f"hold {C.short(held)} k={k}"
    rows, diags, curves = [], [], []
    extra = dict(k=k, tau_scale=tau_scale)
    views_train = [bayes.observed(s) for s in train]
    held_view = bayes.observed(held, k=k)
    for model in models:
        t0 = time.time()
        if model == "single":
            prob = bayes.Problem("single", [held_view], net=net)
            s_idx = 0
        elif model == "pooled":
            prob = bayes.Problem("pooled", views_train + [held_view], net=net)
            s_idx = len(train)
        elif model == "hierarchical":
            prob = bayes.Problem("hierarchical", views_train + [held_view], tau_scale=tau_scale, net=net)
            s_idx = len(train)
        elif model == "gp":
            pred = B.gp_forecast(train, held, k, score_idx, seed=seed)
            rows += score_rows(held, score_idx, pred, model, fold, dict(extra, seconds=time.time() - t0))
            continue
        elif model == "persistence":
            pred = B.persistence(held, k, score_idx)
            rows += score_rows(held, score_idx, pred, model, fold, dict(extra, seconds=0.0))
            continue
        elif model == "single_lsq":
            if k < 2:
                continue
            # The project's existing calibration (32 Latin-hypercube guesses, least squares from
            # the best 8, exact ODE) applied to the first k readings only.
            known = np.arange(k)
            p, _ = C.wt.fit_experiment(held["days"][known], held["y"][known], held["temperature_C"])
            y_hat = C.wt.simulate_experiment(p, held["days"], held["temperature_C"], held["initial_efflux"])[1]
            m = C.log_y(y_hat[score_idx])
            pred = dict(median=m, lo80=np.full_like(m, np.nan), hi80=np.full_like(m, np.nan))
            rows += score_rows(held, score_idx, pred, model, fold, dict(extra, seconds=time.time() - t0))
            continue
        else:
            raise ValueError(model)
        res = calibrate_rule(prob, seed + 13 * held_index + k)
        pred = bayes.predict_series(prob, res, s_idx, held["rel_days"][score_idx])
        rows += score_rows(held, score_idx, pred, model, fold, dict(extra, seconds=time.time() - t0))
        diags.append(diag_row(fold, model, held, res, extra))
        dense = np.linspace(0, held["rel_days"][-1], 81)[1:]
        dp = bayes.predict_series(prob, res, s_idx, dense)
        for d, mm, lo, hi in zip(dense, dp["median"], dp["lo80"], dp["hi80"]):
            curves.append(dict(fold=fold, model=model, series=C.short(held), k=k, tau_scale=tau_scale,
                               day=float(d + held["days"][0]), median=float(np.exp(mm) - C.OFFSET),
                               lo80=float(np.exp(lo) - C.OFFSET), hi80=float(np.exp(hi) - C.OFFSET)))
    return rows, diags, curves


def run_parallel(tasks, fn):
    rows, diags, curves = [], [], []
    with ProcessPoolExecutor(max_workers=min(len(tasks), 12)) as pool:
        for out in pool.map(fn, tasks):
            rows += out[0]
            diags += out[1]
            curves += out[2] if len(out) > 2 else []
    return rows, diags, curves


def loso(series=None, tag="primary"):
    series = series or C.load_series()
    models = ["single", "pooled", "hierarchical", "gp", "persistence", "single_lsq"]
    tasks = [(h, k, series, 1.0, models, SEED) for h in range(len(series)) for k in C.PROTOCOL["validation"]["k_values"]]
    # Prior-sensitivity of partial pooling (protocol: tau prior 0.5 and 2.0) at k = 2, 3.
    tasks += [(h, k, series, ts, ["hierarchical"], SEED) for ts in C.PROTOCOL["priors"]["tau_prior_sensitivity"]
              for h in range(len(series)) for k in (2, 3)]
    rows, diags, curves = run_parallel(tasks, loso_task)
    OUT.mkdir(exist_ok=True)
    pd.DataFrame(curves).to_csv(OUT / f"loso_{tag}_curves.csv", index=False)
    pd.DataFrame(rows).to_csv(OUT / f"loso_{tag}_points.csv", index=False)
    pd.DataFrame(diags).to_csv(OUT / f"loso_{tag}_diagnostics.csv", index=False)
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- Test B

def loro_task(args):
    s_index, drop, all_series, seed = args[:4]
    _apply_mcmc(args)
    net = emulator.load()
    target = all_series[s_index]
    others = [bayes.observed(s) for i, s in enumerate(all_series) if i != s_index]
    view = bayes.observed(target, drop=drop)
    fold = f"{C.short(target)} drop day {target['days'][drop]:g}"
    rows, diags = [], []
    wanted = args[4] if len(args) > 4 else ("single", "hierarchical")
    for model, prob, s_idx in (
            ("single", bayes.Problem("single", [view], net=net), 0),
            ("hierarchical", bayes.Problem("hierarchical", others + [view], net=net), len(others))):
        if model not in wanted:
            continue
        t0 = time.time()
        res = calibrate_rule(prob, seed + 101 * s_index + drop)
        pred = bayes.predict_series(prob, res, s_idx, target["rel_days"][[drop]])
        rows += score_rows(target, np.array([drop]), pred, model, fold, dict(seconds=time.time() - t0))
        diags.append(diag_row(fold, model, target, res))
    return rows, diags


def loro():
    series = C.load_series()
    tasks = [(i, d, series, SEED) for i, s in enumerate(series) for d in range(1, len(s["y"]))]
    rows, diags, _ = run_parallel(tasks, loro_task)
    OUT.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "loro_points.csv", index=False)
    pd.DataFrame(diags).to_csv(OUT / "loro_diagnostics.csv", index=False)


# ----------------------------------------------------------------------------- full-data fits

def full():
    series = C.load_series()
    net = emulator.load()
    views = [bayes.observed(s) for s in series]
    records, curves, diags = [], [], []
    grid = np.linspace(0, 28, 113)
    fits = {}
    for i, s in enumerate(series):
        prob = bayes.Problem("single", [views[i]], net=net)
        res = calibrate_rule(prob, SEED + i)
        fits[("single", i)] = (prob, res, 0)
        diags.append(diag_row("full", "single", s, res))
    prob = bayes.Problem("hierarchical", views, net=net)
    res = calibrate_rule(prob, SEED + 99)
    diags.append(diag_row("full", "hierarchical", series[0], res, dict(series="all four")))
    for i in range(len(series)):
        fits[("hierarchical", i)] = (prob, res, i)
    for (model, i), (pr, rs, s_idx) in fits.items():
        s = series[i]
        q = pr.q_of(rs["draws"])[:, s_idx, :]
        corr = np.corrcoef(q.T)
        rec = dict(model=model, series=C.short(s), temperature_C=s["temperature_C"])
        for d, name in enumerate(C.Q_NAMES):
            rec[f"{name}_median"] = float(np.median(q[:, d]))
            rec[f"{name}_q05"] = float(np.quantile(q[:, d], 0.05))
            rec[f"{name}_q95"] = float(np.quantile(q[:, d], 0.95))
            rec[f"{name}_sd"] = float(q[:, d].std())
        rec["corr_logkclim_logitfclim0"] = float(corr[2, 3])
        rec["corr_logVmax_logkdiff"] = float(corr[0, 1])
        rec["sigma_median"] = float(np.median(np.exp(pr.log_sigma_of(rs["draws"]))))
        records.append(rec)
        days = grid[grid <= s["rel_days"][-1] + 1e-9]
        pred = bayes.predict_series(pr, rs, s_idx, days[1:])
        for d, m, lo, hi in zip(days[1:], pred["median"], pred["lo80"], pred["hi80"]):
            curves.append(dict(model=model, series=C.short(s), day=float(d + s["days"][0]),
                               median=float(np.exp(m) - C.OFFSET), lo80=float(np.exp(lo) - C.OFFSET),
                               hi80=float(np.exp(hi) - C.OFFSET)))
    hier = fits[("hierarchical", 0)][1]
    S = len(series)
    hyper = dict(mu_median=np.median(hier["draws"][:, 4 * S:4 * S + 4], 0).tolist(),
                 tau_median=np.exp(np.median(hier["draws"][:, 4 * S + 4:4 * S + 8], 0)).tolist(),
                 tau_q95=np.exp(np.quantile(hier["draws"][:, 4 * S + 4:4 * S + 8], 0.95, 0)).tolist(),
                 names=C.Q_NAMES)
    OUT.mkdir(exist_ok=True)
    pd.DataFrame(records).to_csv(OUT / "full_parameters.csv", index=False)
    pd.DataFrame(curves).to_csv(OUT / "full_curves.csv", index=False)
    pd.DataFrame(diags).to_csv(OUT / "full_diagnostics.csv", index=False)
    (OUT / "full_hyperparameters.json").write_text(json.dumps(hyper, indent=2), encoding="utf-8")


# ----------------------------------------------------------------------------- secondary

def supplement_task(args):
    mode, k, primary, ustun, seed = args
    net = emulator.load()
    rows, diags = [], []
    if mode == "cherry_with_ustun":
        # Does adding five more wild-type cultivars help the cherry series? (negative-transfer check)
        held = next(s for s in primary if C.short(s) == "Cherry")
        train = [s for s in primary if s is not held] + ustun
        score_idx = np.arange(k, len(held["y"]))
        prob = bayes.Problem("hierarchical", [bayes.observed(s) for s in train] + [bayes.observed(held, k=k)], net=net)
        res = calibrate_rule(prob, seed + k)
        pred = bayes.predict_series(prob, res, len(train), held["rel_days"][score_idx])
        rows += score_rows(held, score_idx, pred, "hierarchical+ustun", f"hold Cherry k={k}", dict(k=k))
        diags.append(diag_row(f"hold Cherry k={k}", "hierarchical+ustun", held, res, dict(k=k)))
    else:
        # Hold out the whole Ustun publication (all five cultivars together).
        held_views = [bayes.observed(s, k=k) for s in ustun]
        train_views = [bayes.observed(s) for s in primary]
        for model in ("single", "pooled", "hierarchical"):
            if model == "single":
                for j, s in enumerate(ustun):
                    prob = bayes.Problem("single", [held_views[j]], net=net)
                    res = calibrate_rule(prob, seed + 31 * j + k)
                    score_idx = np.arange(k, len(s["y"]))
                    pred = bayes.predict_series(prob, res, 0, s["rel_days"][score_idx])
                    rows += score_rows(s, score_idx, pred, model, f"hold Ustun k={k}", dict(k=k))
                continue
            prob = bayes.Problem(model, train_views + held_views, net=net)
            res = calibrate_rule(prob, seed + 7 * k + (model == "pooled"))
            diags.append(diag_row(f"hold Ustun k={k}", model, ustun[0], res, dict(k=k, series="Ustun x5")))
            for j, s in enumerate(ustun):
                score_idx = np.arange(k, len(s["y"]))
                pred = bayes.predict_series(prob, res, len(primary) + j, s["rel_days"][score_idx])
                rows += score_rows(s, score_idx, pred, model, f"hold Ustun k={k}", dict(k=k))
        for s in ustun:
            score_idx = np.arange(k, len(s["y"]))
            rows += score_rows(s, score_idx, B.persistence(s, k, score_idx), "persistence",
                               f"hold Ustun k={k}", dict(k=k))
            rows += score_rows(s, score_idx, B.gp_forecast(primary, s, k, score_idx, seed=seed), "gp",
                               f"hold Ustun k={k}", dict(k=k))
    return rows, diags


def supplement():
    every = C.load_series(include_supplement=True)
    primary = [s for s in every if s["temperature_status"] == "reported"]
    ustun = [s for s in every if s["temperature_status"] == "assumed"]
    tasks = [(mode, k, primary, ustun, SEED) for mode in ("cherry_with_ustun", "hold_ustun") for k in (1, 2, 3)]
    rows, diags, _ = run_parallel(tasks, supplement_task)
    OUT.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "supplement_points.csv", index=False)
    pd.DataFrame(diags).to_csv(OUT / "supplement_diagnostics.csv", index=False)


# ----------------------------------------------------------------------------- parity

class _ExactNet:
    """Stand-in 'emulator' that runs the exact ODE on the grid (slow; parity check only)."""
    def predict(self, x):
        out = np.full((len(x), len(C.GRID_DAYS)), -50.0)
        for i, row in enumerate(np.atleast_2d(x)):
            curve = C.ode_log_curve(row[:4], row[4], 10 ** row[5], cap=emulator.CAP)
            if curve is not None:
                out[i] = curve
        return out


def parity():
    """Same single-series cherry posterior with the emulator and with the exact ODE."""
    cherry = next(s for s in C.load_series() if C.short(s) == "Cherry")
    view = bayes.observed(cherry)
    summary = {}
    saved = dict(C.PROTOCOL["mcmc"])
    for label, net in (("emulator", emulator.load()), ("exact_ode", _ExactNet())):
        if label == "exact_ode":
            C.PROTOCOL["mcmc"].update(steps=1500, burn_in=500)   # exact ODE is ~10^3x slower
        prob = bayes.Problem("single", [view], net=net)
        t0 = time.time()
        run = bayes.ensemble_sample(prob, SEED)
        flat = run["chain"].reshape(-1, prob.dim)
        summary[label] = dict(seconds=time.time() - t0, steps=run["steps"], walkers=run["walkers"],
                              acceptance=float(run["acceptance"]),
                              median=np.median(flat, 0).tolist(),
                              q05=np.quantile(flat, 0.05, 0).tolist(),
                              q95=np.quantile(flat, 0.95, 0).tolist())
        C.PROTOCOL["mcmc"].update(saved)
    summary["names"] = C.Q_NAMES + ["log_sigma"]
    OUT.mkdir(exist_ok=True)
    (OUT / "parity_cherry.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


def parity_gibbs():
    """Amendment 4: parity of the sampler actually used. Same Gibbs sampler, same seed and settings,
    likelihood from the emulator vs from the exact ODE, cherry single-series posterior (all readings)."""
    cherry = next(s for s in C.load_series() if C.short(s) == "Cherry")
    view = bayes.observed(cherry)
    summary = {}
    for label, net in (("emulator", emulator.load()), ("exact_ode", _ExactNet())):
        prob = bayes.Problem("single", [view], net=net)
        t0 = time.time()
        run = bayes.gibbs_sample(prob, SEED, iterations=20000, burn=5000, chains=4, thin=5)
        flat = run["chain"].reshape(-1, prob.dim)
        summary[label] = dict(seconds=time.time() - t0, iterations=20000, burn=5000, chains=4,
                              acceptance=float(run["acceptance"]), rhat=bayes.split_rhat(run["chain"]).tolist(),
                              median=np.median(flat, 0).tolist(), q05=np.quantile(flat, 0.05, 0).tolist(),
                              q95=np.quantile(flat, 0.95, 0).tolist())
    summary["names"] = C.Q_NAMES + ["log_sigma"]
    OUT.mkdir(exist_ok=True)
    (OUT / "parity_gibbs_cherry.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


# ----------------------------------------------------------------------------- amendment 3

RERUN_SEED = SEED + RERUN_SEED_OFFSET


def _failed(diag):
    """Fits failing the checks that have not been rerun yet (each fit is rerun at most once)."""
    fresh = ~diag["rerun"].fillna(False).astype(bool) if "rerun" in diag else np.ones(len(diag), bool)
    bad = (diag.rhat_max > C.PROTOCOL["mcmc"]["rhat_target"]) | (diag.ode_importance_efficiency < 0.10)
    return diag[bad & fresh]


def _replace(path, new_rows, keys):
    old = pd.read_csv(path)
    new = pd.DataFrame(new_rows)
    if new.empty:
        return
    drop = old.set_index(keys).index.isin(new.set_index(keys).index)
    pd.concat([old[~drop], new], ignore_index=True).to_csv(path, index=False)


def rerun():
    """Rerun every fit that fails the convergence checks (diagnostics only decide)."""
    series = C.load_series()
    names = [C.short(s) for s in series]
    log = []
    # leave-one-series-out
    path = OUT / "loso_primary_diagnostics.csv"
    if path.exists():
        diag = pd.read_csv(path)
        bad = _failed(diag)
        tasks = []
        for _, r in bad.iterrows():
            h = names.index(r.series)
            tasks.append((h, int(r.k), series, float(r.tau_scale), [r.model], RERUN_SEED, dict(RERUN)))
        log.append(dict(stage="loso", reran=len(tasks)))
        if tasks:
            rows, diags, curves = run_parallel(tasks, loso_task)
            keys = ["fold", "model", "tau_scale"]
            _replace(OUT / "loso_primary_points.csv", rows, keys)
            _replace(OUT / "loso_primary_curves.csv", curves, keys)
            for d in diags:
                d["rerun"] = True
            _replace(path, diags, keys)
    # within-series leave-one-reading-out
    path = OUT / "loro_diagnostics.csv"
    if path.exists():
        diag = pd.read_csv(path)
        bad = _failed(diag)
        tasks = []
        for _, r in bad.iterrows():
            i = names.index(r.series)
            day = float(r.fold.split("drop day ")[1])
            drop = int(np.flatnonzero(np.isclose(series[i]["days"], day))[0])
            tasks.append((i, drop, series, RERUN_SEED, (r.model,), dict(RERUN)))
        log.append(dict(stage="loro", reran=len(tasks)))
        if tasks:
            rows, diags, _ = run_parallel(tasks, loro_task)
            for d in diags:
                d["rerun"] = True
            _replace(OUT / "loro_points.csv", rows, ["fold", "model"])
            _replace(path, diags, ["fold", "model"])
    (OUT / "rerun_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    print(log)


if __name__ == "__main__":
    C.check_frozen_model()
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    jobs = dict(loso=loso, loro=loro, full=full, supplement=supplement, parity=parity, parity_gibbs=parity_gibbs, rerun=rerun)
    for name in ([j for j in jobs if j != "rerun"] if what == "all" else [what]):   # rule now inside every fit
        t0 = time.time()
        print(f"== {name}", flush=True)
        jobs[name]()
        print(f"== {name} done in {time.time() - t0:.0f} s", flush=True)
