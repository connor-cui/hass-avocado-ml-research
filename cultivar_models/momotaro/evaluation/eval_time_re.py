"""Synthetic evaluation of the per-series timing random effect (Spec.time_re_sd) against the frozen model.
AI-written (Claude), 2026-12-11. Exploratory and synthetic only: no Momotaro values are fitted. Never replaces
criterion 4.

Data: the real development design (time points, weights, sd_dig) at the prior centre (Ailsa Craig theta and kclim,
f0 0.24, sigma 0.15, lab scale 1), with one of three between-series perturbations:
  scale  - each series' clock runs at exp(e), e ~ N(0, s)  (the effect the random effect models)
  shift  - each series is delayed/advanced by d ~ N(0, s) days  (misspecified: a lag, not a rate)
  f0lot  - each series' logit f0 is offset by N(0, s), while A3 shares one f0 in the fit  (misspecified: maturity)
For kind = scale and truth 59 the random streams equal evaluation/eval_timing_noise.py, so its frozen rows are the
paired frozen fits for these datasets (no frozen scale/59 refit is run here; an independent check replayed the seed
key and reproduced all 504 stored time-scale perturbations exactly, 2026-12-12).

Replicates: 12 for core and mech, 8 for tau and range (compute: one fit plus profile takes 10-30 min on one core).
Fits: frozen (Spec()) or random effect with tau = 0.05 / 0.1 / 0.2; 4 starts centred at the truth (as in
criterion 4); Ea-prior-free profile interval for every replicate.

Metrics per replicate: estimate, convergence, profile interval, coverage, interval cut at a bound, fitted sigma,
fitted vs true per-series timing offsets (scale), population peak-time error at 15/20/25 C for a new lot
(lt = 0, A3 f0), and run time.

Usage:  python -I evaluation/eval_time_re.py <batch> [workers]     (batches: core, mech, tau, range, struct, lag, lag2)
        python -I evaluation/eval_time_re.py summary
Rows: results/evaluation/time_re_recovery.jsonl (resumable; finished (scenario, rep) pairs are skipped).
"""
import sys, os, json, copy, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from scipy.special import logit, expit
from concurrent.futures import ProcessPoolExecutor, as_completed
from momotaro import model as M, fit as FT, data as D

OUT = ARM + r"\results\evaluation"
ROWS = OUT + r"\time_re_recovery.jsonl"
N_REP = 12
TAU = {"frozen": None, "re05": 0.05, "re10": 0.1, "re20": 0.2}
# model -> (tau of log time-scale RE, SD of logit-f0 maturity RE, SD in days of the lag RE); 12-11 structure study
# after the literature review; 12-13 lag models after the diagnostic sweep (W2) and the second literature review
MODELS = {m: (t, None, None) for m, t in TAU.items()}
MODELS.update({"re30": (0.3, None, None), "mf05": (None, 0.5, None), "both": (0.3, 0.5, None),
               "sh20": (None, None, 2.0), "lsh": (0.3, None, 2.0), "lot30": (0.3, None, None)})
# clock level per model (12-13): "lot30" shares one log time-scale per f0 group (sensitivity option only)
LEVEL = {"lot30": "lot"}
SEEDS = {"scale": 20261212, "shift": 20261213, "f0lot": 20261214, "lotscale": 20261215}

# scenario = (kind, s, truth Ea, model)
BATCHES = {
    # frozen rows for scale/59 already exist (eval_timing_noise.py, identical data); none is refitted here
    "core": [("scale", s, 59.0, "re10") for s in (0.0, 0.1, 0.2)],
    "mech": [("shift", 1.0, 59.0, m) for m in ("frozen", "re10")] + [("f0lot", 0.3, 59.0, m) for m in ("frozen", "re10")],
    "tau": [("scale", 0.1, 59.0, "re05"), ("scale", 0.1, 59.0, "re20"), ("scale", 0.2, 59.0, "re20")],
    "range": [("scale", 0.1, ea, m) for ea in (35.0, 90.0) for m in ("frozen", "re10")],
    # structure study (selection rule logged in docs/momotaro_deviations_log.md before this batch ran)
    "struct": [(k, s, 59.0, m) for k, s in (("scale", 0.1), ("shift", 1.0), ("f0lot", 0.3))
               for m in ("re30", "mf05", "both")] + [("scale", 0.0, 59.0, "both")],
    # lag study (design and selection rule logged in docs/momotaro_deviations_log.md, 12-13 lag row, before it ran);
    # cells ordered so the most informative finish first (smallest batches first)
    "lag": [(k, s, 59.0, m) for k, s in (("shift", 1.0), ("scale", 0.1)) for m in ("sh20", "lsh")],
    "lag2": [(k, s, 59.0, m) for k, s in (("f0lot", 0.3), ("scale", 0.0)) for m in ("sh20", "lsh")],
    # lot-clock sensitivity study (rule logged in docs/momotaro_deviations_log.md, 12-13 lot-clock row, before it ran)
    "lotclk": [(k, s, 59.0, "lot30") for k, s in (("scale", 0.1), ("shift", 1.0), ("f0lot", 0.3), ("scale", 0.0),
                                                     ("lotscale", 0.1))],
}
N_REPS = {"core": 12, "mech": 12, "tau": 8, "range": 8, "struct": 8, "lag": 8, "lag2": 8, "lotclk": 8}


def sid(sc):
    return f"{sc[0]}|{sc[1]}|{sc[2]}|{sc[3]}"


def centre_params(ser, ea):
    spec = FT.Spec(); names, free, fixed = FT.layout(ser, spec)
    p = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": ea, "log_sigma": np.log(0.15)}
    for n in free:
        if n.startswith("f0:"): p[n] = float(logit(0.24))
        if n.startswith("ls:"): p[n] = 0.0
    return p


def simulate(ser0, params, kind, s_val, ea, rep):
    """Same draw order as eval_timing_noise.py: per series, one perturbation draw, then the noise vector."""
    key = [SEEDS[kind], int(round(s_val * 100)), rep] + ([] if ea == 59.0 else [int(ea)])
    rng = np.random.default_rng(key)
    ser = copy.deepcopy(ser0); sig = np.exp(params["log_sigma"]); truth_pert = {}; lot_e = {}
    for s in ser:
        e = rng.normal(0, s_val) if s_val > 0 else 0.0
        truth_pert[s["id"]] = float(e)
        tmp = dict(s); q = dict(params)
        if kind == "scale":
            tmp["t"] = s["t"] * np.exp(e)
        elif kind == "shift":
            tmp["t"] = np.clip(s["t"] + e, 0.0, None)
        elif kind == "lotscale":  # one log time-scale per harvest lot (f0 group), shared by its series (12-13)
            e = lot_e.setdefault(s["f0_group"], e); truth_pert[s["id"]] = float(e)
            tmp["t"] = s["t"] * np.exp(e)
        elif kind == "f0lot":
            k = f"f0:{FT.f0_key(s, FT.Spec())}"; q[k] = q[k] + e
        y = FT.predict_series(q, tmp, FT.Spec())
        s["z"] = np.log(np.clip(y, 0, None) + D.C_LOG) + rng.normal(0, np.sqrt(sig ** 2 + s["sd_dig"] ** 2))
        s["y"] = np.exp(s["z"]) - D.C_LOG
    return ser, truth_pert


def peak_time(p, temp, f0_logit, horizon=120.0):
    """Population peak day of efflux for a new lot (lt = 0); NaN if no peak inside the horizon (no take-off)."""
    t = np.arange(0.0, horizon, 0.05)
    try:
        y = M.efflux(t, np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"], float(expit(f0_logit)),
                     temp, log_scale=0.0)
    except Exception:
        return float("nan")
    i = int(np.argmax(y))
    return float(t[i]) if 0 < i < t.size - 1 else float("nan")


def job(args):
    ser0, sc, rep = args
    kind, s_val, ea, model = sc
    t0 = time.time()
    params = centre_params(ser0, ea)
    ser, pert = simulate(ser0, params, kind, s_val, ea, rep)
    spec = FT.Spec(time_re_sd=MODELS[model][0], f0_re_sd=MODELS[model][1], shift_re_sd=MODELS[model][2],
                   time_re_level=LEVEL.get(model, "series"))
    row = {"scenario": sid(sc), "kind": kind, "s": s_val, "truth": ea, "model": model, "rep": rep}
    try:
        r = FT.fit(ser, spec, n_starts=4, seed=7000 + rep, centre=dict(params))
        q = r["params"]
        lo, hi, xhat, clo, chi = FT.profile_interval(ser, spec, "ea")
        row.update(ea=float(q["ea"]), success=bool(r["success"]), lo=float(lo), hi=float(hi), prof_min=float(xhat),
                   covers=bool(lo <= ea <= hi), cut_lo=bool(clo), cut_hi=bool(chi),
                   sigma_hat=float(np.exp(q["log_sigma"])), objective=float(r["objective"]),
                   f0_A3=float(expit(q["f0:A3"])),
                   lt_hat={k[3:]: float(v) for k, v in q.items() if k.startswith("lt:")},
                   mf_hat={k[3:]: float(v) for k, v in q.items() if k.startswith("mf:")},
                   sh_hat={k[3:]: float(v) for k, v in q.items() if k.startswith("sh:")}, pert=pert)
        for T in (15.0, 20.0, 25.0):
            pt_hat = peak_time(q, T, q["f0:A3"]); pt_true = peak_time(params, T, params["f0:A3"])
            row[f"peak_err_{int(T)}"] = pt_hat - pt_true
            row[f"peak_true_{int(T)}"] = pt_true
    except Exception as e:
        row.update(success=False, error=repr(e))
    row["runtime_s"] = round(time.time() - t0, 1)
    return row


def dedupe(rows):
    """One row per (scenario, rep): the first with a result, else the first error row (12-13 lot-clock rule)."""
    keep = {}
    for r in rows:
        k = (r["scenario"], r["rep"]); old = keep.get(k)
        if old is None or ("ea" not in old and "ea" in r):
            keep[k] = r
    return list(keep.values())


def load_rows():
    if not os.path.exists(ROWS): return []
    return dedupe([json.loads(l) for l in open(ROWS) if l.strip()])


def wilson(k, n, z=1.96):
    if n == 0: return [float("nan")] * 2
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [float((c - h) / d), float((c + h) / d)]


def interval_score(lo, hi, x, alpha=0.05):
    """Gneiting & Raftery (2007) interval score: width plus 2/alpha times the miss distance (lower is better)."""
    return (hi - lo) + (2 / alpha) * (max(lo - x, 0) + max(x - hi, 0))


def summarise():
    rows = load_rows(); out = {}
    for sc in dict.fromkeys(r["scenario"] for r in rows):
        rs = [r for r in rows if r["scenario"] == sc]; ok = [r for r in rs if "ea" in r]
        if not ok: out[sc] = {"n": len(rs), "errors": len(rs)}; continue
        tr = ok[0]["truth"]; e = np.array([r["ea"] for r in ok]); k = int(sum(r["covers"] for r in ok))
        d = {"n": len(rs), "errors": len(rs) - len(ok), "not_converged": sum(not r["success"] for r in ok),
             "median_ratio": float(np.median(e) / tr), "mean_err": float(np.mean(e - tr)), "sd": float(e.std(ddof=1)),
             "rmse": float(np.sqrt(np.mean((e - tr) ** 2))), "median_abs_err": float(np.median(np.abs(e - tr))),
             "coverage": k, "coverage_wilson95": wilson(k, len(ok)),
             "median_width": float(np.median([r["hi"] - r["lo"] for r in ok])),
             "mean_interval_score": float(np.mean([interval_score(r["lo"], r["hi"], tr) for r in ok])),
             "cut_hi": int(sum(r["cut_hi"] for r in ok)), "cut_lo": int(sum(r["cut_lo"] for r in ok)),
             "median_sigma_hat": float(np.median([r["sigma_hat"] for r in ok])),
             "median_runtime_s": float(np.median([r["runtime_s"] for r in rs]))}
        # z-scores of the estimate using the profile half-width as a 1.96-SD proxy (calibration of interval size)
        hw = np.array([(r["hi"] - r["lo"]) / (2 * 1.96) for r in ok]); d["sd_z"] = float(np.std((e - tr) / hw, ddof=1))
        for T in (15, 20, 25):
            pe = np.array([r.get(f"peak_err_{T}", np.nan) for r in ok], float)
            d[f"peak_err_{T}_median_abs"] = float(np.nanmedian(np.abs(pe))) if np.isfinite(pe).any() else None
            d[f"peak_err_{T}_n_nan"] = int(np.sum(~np.isfinite(pe)))
        if (ok[0]["kind"] == "scale" and MODELS[ok[0]["model"]][0] is not None and ok[0]["s"] > 0
                and LEVEL.get(ok[0]["model"], "series") == "series"):
            a = np.array([v for r in ok for v in r["pert"].values()]); b = np.array([r["lt_hat"][k_] for r in ok for k_ in r["pert"]])
            d["lt_corr"] = float(np.corrcoef(a, b)[0, 1]); d["lt_shrink_slope"] = float(np.polyfit(a, b, 1)[0])
            a15 = np.array([r["pert"]["A3-F2-15C"] for r in ok]); b15 = np.array([r["lt_hat"]["A3-F2-15C"] for r in ok])
            d["lt_corr_15C"] = float(np.corrcoef(a15, b15)[0, 1])
            d["ea_err_vs_15C_pert_corr"] = float(np.corrcoef(a15, e - tr)[0, 1])
        if ok[0]["s"] > 0:
            a15 = np.array([r["pert"]["A3-F2-15C"] for r in ok])
            d["ea_err_vs_15C_pert_corr"] = float(np.corrcoef(a15, e - tr)[0, 1])
        out[sc] = d
    json.dump({"design": "real development design; prior centre; 12 replicates per scenario; 4 starts; profiles",
               "scenario_key": "kind|s|truth|model", "summary": out},
              open(OUT + r"\time_re_recovery_summary.json", "w"), indent=1)
    for sc, d in out.items():
        print(sc, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()
                   if k in ("n", "not_converged", "median_ratio", "sd", "rmse", "coverage", "median_width",
                            "mean_interval_score", "cut_hi", "median_sigma_hat", "lt_corr", "ea_err_vs_15C_pert_corr",
                            "median_runtime_s")})


if __name__ == "__main__":
    if sys.argv[1] == "summary":
        summarise(); sys.exit()
    batch = sys.argv[1]; workers = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    ser0 = D.load_development()
    for s in ser0: s["y"] = None; s["z"] = None
    done = {(r["scenario"], r["rep"]) for r in load_rows() if "ea" in r}
    if batch.startswith("lotref:"):  # the chosen model on the lot-clock cells it lacks (12-13 lot-clock rule)
        m = batch.split(":", 1)[1]
        if m not in ("re30", "mf05", "both", "sh20", "lsh"):
            raise SystemExit(f"lotref takes the model chosen by the struct and lag rules, not {m}")
        BATCHES[batch] = [("lotscale", 0.1, 59.0, m), ("scale", 0.0, 59.0, m)]; N_REPS[batch] = 8
    jobs = [(ser0, sc, rep) for rep in range(N_REPS[batch]) for sc in BATCHES[batch] if (sid(sc), rep) not in done]
    print("jobs to run", len(jobs), flush=True)
    # rows are saved as each job finishes (12-13; ex.map held finished rows until earlier jobs ended)
    if workers <= 1:
        it = map(job, jobs)
    else:
        ex = ProcessPoolExecutor(workers); it = (f.result() for f in as_completed([ex.submit(job, j) for j in jobs]))
    for row in it:
        with open(ROWS, "a") as fh: fh.write(json.dumps(row) + "\n")
        print(json.dumps({k: row.get(k) for k in ("scenario", "rep", "ea", "lo", "hi", "covers", "success", "runtime_s", "error")}), flush=True)
    summarise()
