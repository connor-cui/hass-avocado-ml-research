"""Calibration study for the Ea profile interval (research report recommendations 2 and 3). AI-written (Claude),
2026-12-13. Exploratory and synthetic only: no Momotaro values are fitted. Design logged in
docs/momotaro_deviations_log.md (12-13 calibration row) before any row was computed.

Question: with the random-effect model, is the chi-square profile cut (1.92 on the objective = 3.84 on the deviance)
right, and does the Laplace-corrected profile (fit.re_logdet) or a simulation-calibrated cut do better?

Data: identical to evaluation/eval_time_re.py (same simulator, same seed keys), so rep r of a cell here is the same
dataset as rep r of the matching eval_time_re.py cell. Cells: (scale 0.1, Ea 59), (scale 0.1, Ea 90),
(shift 1.0, Ea 59), each fitted with one model (command-line argument; the struct study's selected model).
For every dataset: prior-free fit (4 starts at the truth, as criterion 4), then fit.profile_curve on the Ea grid
25, 30, ..., 145 plus the truth, the minimiser and a 2.5-step grid within 12.5 of the minimiser, giving the joint-MAP
and the Laplace-corrected profiles, and (points within 5 of the minimum) the Laplace and AGHQ marginal objectives.

Per dataset it stores the curves and the profile value at the truth, W = 2 * dev(truth), for both versions.
Decision test (12-13 rule repair): cross-cell calibrated coverage, the cut for a cell being the 95th percentile of W
pooled over the other cells of the same model (never below 3.84), plus the median interval score.
Metrics (summary): coverage at the chi-square cut; bias of the joint and of the Laplace-profile grid minimiser
(W1 diagnostic) and the random effects' effective degrees of freedom with a REML-type sigma; the 95th percentile of W per cell and pooled; leave-one-out
calibrated coverage (cut for dataset i = the 95 % order statistic of W over the other datasets of the same cell,
i.e. their maximum when n <= 20; with 12 datasets the 95 % rank is not reachable, so the maximum of the other 11
guarantees only 11/12 = 91.7 % under exchangeability and the result is judged against that, not 95 %; code review
12-13, finding 2); widths and interval scores under each cut;
curve shape (one-sided at the upper bound, number of separate dips below the cut).

Usage:  python -I evaluation/eval_calib.py run <model> <cell|all> [workers]
        python -I evaluation/eval_calib.py summary
Rows: results/evaluation/calib_profile.jsonl (resumable; written as each dataset finishes, in any order).
"""
import sys, os, json, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM); sys.path.insert(0, ARM + r"\evaluation")
import momotaro  # noqa: F401
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed
from momotaro import fit as FT, data as D
import eval_time_re as E

OUT = ARM + r"\results\evaluation"
ROWS = OUT + r"\calib_profile.jsonl"
CELLS = {"scale59": ("scale", 0.1, 59.0), "scale90": ("scale", 0.1, 90.0), "shift59": ("shift", 1.0, 59.0)}
N_REP = 12
GRID = np.arange(25.0, 145.01, 5.0)
CHI = 1.92


def job(args):
    ser0, cell, model, rep = args
    kind, s_val, ea = CELLS[cell]
    t0 = time.time()
    params = E.centre_params(ser0, ea)
    ser, pert = E.simulate(ser0, params, kind, s_val, ea, rep)
    spec = FT.Spec(time_re_sd=E.MODELS[model][0], f0_re_sd=E.MODELS[model][1], shift_re_sd=E.MODELS[model][2])
    sp0 = FT.Spec(**{**spec.__dict__, "drop_prior": ("ea",)})
    row = {"cell": cell, "kind": kind, "s": s_val, "truth": ea, "model": model, "rep": rep}
    try:
        rf = FT.fit(ser, sp0, n_starts=4, seed=7000 + rep, centre=dict(params))
        fine = rf["params"]["ea"] + np.arange(-12.5, 12.51, 2.5)   # resolves the 1.92 crossings near the minimum
        c = FT.profile_curve(ser, spec, "ea", np.concatenate([GRID, [ea], fine]), res_free=rf, aghq_below=5.0)
        g = np.array(c["grid"]); it = int(np.argmin(np.abs(g - ea)))
        try:
            dfi = FT.re_effective_df(rf["params"], ser, sp0)
        except Exception as e:  # diagnostic only
            dfi = {"error": repr(e)}
        row.update(success=bool(rf["success"]), xhat=c["xhat"], curve=c, re_df=dfi,
                   W_joint=2 * c["dev_joint"][it], W_laplace=2 * c["dev_laplace"][it])
    except Exception as e:
        row.update(success=False, error=repr(e))
    row["runtime_s"] = round(time.time() - t0, 1)
    return row


def load_rows():
    """All rows; a repeated (cell, model, rep) keeps the first (a double launch must not count twice)."""
    if not os.path.exists(ROWS): return []
    out, seen = [], set()
    for l in open(ROWS):
        if l.strip():
            r = json.loads(l); k = (r.get("cell"), r.get("model"), r.get("rep"), "curve" in r)
            if k not in seen:
                seen.add(k); out.append(r)
    return out


def n_dips(dev, cut):
    below = np.isfinite(dev) & (dev <= cut)
    return int(np.sum(below[1:] & ~below[:-1]) + below[0])


def summarise():
    allrows = load_rows()
    rows = [r for r in allrows if "curve" in r]
    out = {}
    for key in sorted({(r["cell"], r["model"]) for r in rows}):
        rs = sorted([r for r in rows if (r["cell"], r["model"]) == key], key=lambda r: r["rep"])
        tr = rs[0]["truth"]
        d = {"n": len(rs), "n_errors": sum(1 for r in allrows if (r.get("cell"), r.get("model")) == key and "curve" not in r),
             "n_free_fit_not_converged": int(sum(not r["success"] for r in rs))}
        for ver in ("joint", "laplace"):
            W = np.array([r[f"W_{ver}"] for r in rs], float)
            fin = np.isfinite(W)
            d[f"{ver}_coverage_chi2"] = int(np.sum(W[fin] <= 2 * CHI)); d[f"{ver}_n_finite"] = int(fin.sum())
            d[f"{ver}_W_q95"] = float(np.quantile(W[fin], 0.95)) if fin.any() else None
            d[f"{ver}_W_median"] = float(np.median(W[fin])) if fin.any() else None
            loo_cov, widths, isc, isc_chi, wid_chi, one_sided, dips = 0, [], [], [], [], 0, []
            for i, r in enumerate(rs):
                g = np.array(r["curve"]["grid"]); dev = np.array(r["curve"][f"dev_{ver}"], float)
                others = np.delete(W, i); others = others[np.isfinite(others)]
                k = int(np.ceil(0.95 * (others.size + 1))) - 1
                cut_i = (np.sort(others)[min(k, others.size - 1)] / 2) if others.size else CHI
                cut_i = max(cut_i, CHI)  # calibration may only widen (pre-registered)
                lo, hi, _, chi_ = FT.interval_from_curve(g, dev, cut_i)
                lo2, hi2, _, chi2 = FT.interval_from_curve(g, dev, CHI)
                if np.isfinite(lo):
                    loo_cov += int(lo <= tr <= hi); widths.append(hi - lo); isc.append(E.interval_score(lo, hi, tr))
                if np.isfinite(lo2):
                    wid_chi.append(hi2 - lo2); isc_chi.append(E.interval_score(lo2, hi2, tr)); one_sided += int(chi2)
                dips.append(n_dips(dev, CHI))
            d[f"{ver}_coverage_loo_calibrated"] = loo_cov; d[f"{ver}_n_loo_intervals"] = len(widths)
            # decision test (12-13 rule repair): cut from W pooled over the OTHER cells of the same model
            Wo = np.array([r[f"W_{ver}"] for r in rows if r["model"] == key[1] and r["cell"] != key[0]], float)
            Wo = Wo[np.isfinite(Wo)]
            if Wo.size:
                cut_x = max(float(np.quantile(Wo, 0.95)) / 2, CHI); cov_x, isx, wx, nx = 0, [], [], 0
                for r in rs:
                    g = np.array(r["curve"]["grid"]); dev = np.array(r["curve"][f"dev_{ver}"], float)
                    lo, hi, _, _ = FT.interval_from_curve(g, dev, cut_x)
                    if np.isfinite(lo):
                        nx += 1; cov_x += int(lo <= tr <= hi); isx.append(E.interval_score(lo, hi, tr)); wx.append(hi - lo)
                d[f"{ver}_crosscell_cut_W"] = 2 * cut_x; d[f"{ver}_crosscell_coverage"] = cov_x
                d[f"{ver}_crosscell_n"] = nx; d[f"{ver}_crosscell_median_IS"] = float(np.median(isx)) if isx else None
                d[f"{ver}_crosscell_median_width"] = float(np.median(wx)) if wx else None
            d[f"{ver}_median_width_chi2"] = float(np.median(wid_chi)) if wid_chi else None
            d[f"{ver}_median_width_calibrated"] = float(np.median(widths)) if widths else None
            d[f"{ver}_mean_IS_chi2"] = float(np.mean(isc_chi)) if isc_chi else None
            d[f"{ver}_median_IS_chi2"] = float(np.median(isc_chi)) if isc_chi else None
            d[f"{ver}_mean_IS_calibrated"] = float(np.mean(isc)) if isc else None
            d[f"{ver}_median_IS_calibrated"] = float(np.median(isc)) if isc else None
            d[f"{ver}_cut_at_upper_bound_chi2"] = one_sided
            d[f"{ver}_multi_dip"] = int(sum(x > 1 for x in dips))
        xh = np.array([r["xhat"] for r in rs]); d["prior_free_bias"] = float(np.mean(xh - tr))
        # W1 diagnostic (research note joint_map_bias.md): bias of the Laplace-profile minimiser vs the joint one;
        # what disappears is the joint-mode effect, what stays is ordinary small-sample (Box-type) bias
        xl = []
        for r in rs:
            g = np.array(r["curve"]["grid"]); dl = np.array(r["curve"]["dev_laplace"], float)
            xl.append(g[np.nanargmin(dl)] if np.isfinite(dl).any() else np.nan)
        xl = np.array(xl, float)
        # AGHQ vs Laplace marginal near the minimum (points with joint deviation < 5): interval from each curve
        ivs = {"marg_laplace": [], "marg_aghq": []}
        for r in rs:
            g = np.array(r["curve"]["grid"])
            for kk in ivs:
                m = np.array(r["curve"].get(kk, [np.nan] * g.size), float)
                if np.isfinite(m).sum() >= 2:
                    lo_, hi_, _, _ = FT.interval_from_curve(g, m - np.nanmin(m)); ivs[kk].append((lo_, hi_))
        for kk, v in ivs.items():
            if v:
                v = np.array(v, float)
                d[f"{kk}_coverage"] = int(np.sum((v[:, 0] <= tr) & (tr <= v[:, 1])))
                d[f"{kk}_median_width"] = float(np.nanmedian(v[:, 1] - v[:, 0]))
        d["laplace_min_bias"] = float(np.nanmean(xl - tr)); d["joint_grid_min_bias"] = float(np.mean(
            [np.array(r["curve"]["grid"])[np.nanargmin(r["curve"]["dev_joint"])] - tr for r in rs]))
        sg = [(r["re_df"]["sigma"], r["re_df"]["sigma_reml_type"], r["re_df"]["re_df"]) for r in rs
              if isinstance(r.get("re_df"), dict) and "sigma" in r["re_df"]]
        if sg:
            sg = np.array(sg); d["sigma_joint_median"] = float(np.median(sg[:, 0]))
            d["sigma_reml_type_median"] = float(np.median(sg[:, 1])); d["re_df_median"] = float(np.median(sg[:, 2]))
        d["median_runtime_s"] = float(np.median([r["runtime_s"] for r in rs]))
        out[f"{key[0]}|{key[1]}"] = d
    allW = {ver: np.array([r[f"W_{ver}"] for r in rows], float) for ver in ("joint", "laplace")}
    pooled = {ver: (float(np.nanquantile(w, 0.95)) if np.isfinite(w).any() else None) for ver, w in allW.items()}
    json.dump({"design": "eval_calib.py docstring; synthetic only", "chi2_deviance_cut": 2 * CHI,
               "pooled_W_q95": pooled, "cells": out}, open(OUT + r"\calib_profile_summary.json", "w"), indent=1)
    print(json.dumps({"pooled_W_q95": pooled}, indent=1))
    for k, d in out.items():
        print(k, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in d.items()})


if __name__ == "__main__":
    if sys.argv[1] == "summary":
        summarise(); sys.exit()
    model, which = sys.argv[2], sys.argv[3]
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    cells = list(CELLS) if which == "all" else which.split(",")
    ser0 = D.load_development()
    for s in ser0: s["y"] = None; s["z"] = None
    done = {(r["cell"], r["model"], r["rep"]) for r in load_rows() if "curve" in r}
    jobs = [(ser0, c, model, rep) for rep in range(N_REP) for c in cells if (c, model, rep) not in done]
    print("jobs to run", len(jobs), flush=True)
    with ProcessPoolExecutor(workers) as ex:
        futs = [ex.submit(job, j) for j in jobs]
        for f in as_completed(futs):
            row = f.result()
            with open(ROWS, "a") as fh: fh.write(json.dumps(row) + "\n")
            print(json.dumps({k: row.get(k) for k in ("cell", "model", "rep", "xhat", "W_joint", "W_laplace",
                                                      "success", "runtime_s", "error")}), flush=True)
    summarise()
