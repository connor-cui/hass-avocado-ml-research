"""Which series' timing perturbation drives the Ea error in the frozen timing-noise study (report 5b)?
Replays the random streams of eval_timing_noise.py (same draw order: per series one time-scale draw, then the noise
vector), recovers each replicate's true per-series log time-scales e_i, and regresses the Ea error on them.
Synthetic only. AI-written (Claude), 2026-12-11. Output: results/evaluation/timing_noise_drivers.json"""
import sys, json
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from momotaro import data as D
from momotaro import model as M

R = 8.314462618e-3
ser0 = D.load_development()
rows = [json.loads(l) for l in open(ARM + r"\results\evaluation\timing_noise_recovery.jsonl")]
out = {}
for s_val in (0.1, 0.2):
    E, err = [], []
    for r in rows:
        if r["s_time"] != s_val or "ea" not in r: continue
        rng = np.random.default_rng([20261212, int(s_val * 100), r["rep"]])
        e = []
        for s in ser0:
            e.append(rng.normal(0, s_val)); rng.normal(0, 1, len(s["t"]))   # noise draws (values unused)
        E.append(e); err.append(r["ea"] - 59.0)
    E, err = np.array(E), np.array(err)
    ids = [s["id"] for s in ser0]
    corr = {i: float(np.corrcoef(E[:, k], err)[0, 1]) for k, i in enumerate(ids)}
    # contrast predicted by plain Arrhenius arithmetic: a 15 C clock slower by e (t * exp(e) with e < 0 means slower)
    # looks like extra activation energy dEa = -R e / (1/288.15 - 1/298.15) relative to the 25 C series
    k15, k25 = ids.index("A3-F2-15C"), ids.index("A3-F2-25C")
    contrast = E[:, k15] - E[:, [i for i, x in enumerate(ids) if x.endswith("25C") or x.startswith("A1")]].mean(1)
    arr = -R * contrast / (1 / 288.15 - 1 / 298.15)
    slope = float(np.polyfit(arr, err, 1)[0])
    out[str(s_val)] = {"n": int(len(err)), "corr_err_with_series_e": corr,
                       "corr_err_with_arrhenius_prediction": float(np.corrcoef(arr, err)[0, 1]),
                       "slope_err_on_arrhenius_prediction": slope,
                       "rows": [{"rep": int(k), "err": float(a), "e15": float(E[k, k15]), "arr_pred": float(b)}
                                for k, (a, b) in enumerate(zip(err, arr))]}
    # multiple regression of the error on the three A3 perturbations and the A1 mean (least squares, intercept)
    X = np.c_[np.ones(len(err)), E[:, ids.index("A3-F2-15C")], E[:, ids.index("A3-F2-20C")], E[:, ids.index("A3-F2-25C")],
              E[:, :5].mean(1)]
    b, *_ = np.linalg.lstsq(X, err, rcond=None)
    fit_ = X @ b; r2 = 1 - np.sum((err - fit_) ** 2) / np.sum((err - err.mean()) ** 2)
    # Arrhenius arithmetic if Ea were set by the 20 vs 25 C contrast alone: dEa = R (e25 - e20) / (1/293.15 - 1/298.15)
    pair = R * (E[:, ids.index("A3-F2-25C")] - E[:, ids.index("A3-F2-20C")]) / (1 / 293.15 - 1 / 298.15)
    out[str(s_val)].update({"regression": {"terms": ["intercept", "e15", "e20", "e25", "e_A1_mean"],
                                           "coef": b.tolist(), "r2": float(r2)},
                            "arrhenius_20_25_coef_per_unit_e": float(R / (1 / 293.15 - 1 / 298.15)),
                            "corr_err_with_20_25_prediction": float(np.corrcoef(pair, err)[0, 1]),
                            "slope_err_on_20_25_prediction": float(np.polyfit(pair, err, 1)[0]),
                            "sd_20_25_prediction": float(pair.std(ddof=1)), "sd_err": float(err.std(ddof=1))})
    print(s_val, "regression coef", np.round(b, 1), "R2", round(r2, 3), "| Arrhenius 20/25 coef", round(R / (1 / 293.15 - 1 / 298.15), 1))
    print("  20/25 prediction: corr", round(out[str(s_val)]["corr_err_with_20_25_prediction"], 3), "slope",
          round(out[str(s_val)]["slope_err_on_20_25_prediction"], 2), "sd pred", round(pair.std(ddof=1), 1), "sd err", round(err.std(ddof=1), 1))
    print(s_val, "corr per series", {k: round(v, 2) for k, v in corr.items()})
    print("  corr with Arrhenius-predicted error", round(out[str(s_val)]["corr_err_with_arrhenius_prediction"], 3),
          "slope", round(slope, 2))
    for k in np.argsort(arr):
        print("   e15 %+.3f  arrhenius-pred %+6.1f  actual err %+6.1f" % (E[k, k15], arr[k], err[k]))
json.dump(out, open(ARM + r"\results\evaluation\timing_noise_drivers.json", "w"), indent=1)
