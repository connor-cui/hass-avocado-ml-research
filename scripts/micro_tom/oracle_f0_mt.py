"""Oracle f0 and oracle temperature (exploratory; design and corrections in the deviations log, 2026-12-13).
Kinetics fixed; one quantity moves so the model's peak day is nearest the observed peak day: the cold-start gap
(initial climacteric fraction above f*), or, with the pooled gap, the temperature. Within-model checks only.

    python -I scripts/micro_tom/oracle_f0_mt.py --tag lolo_primary_mt
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.micro_tom import diagnostics_mt as D  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"
GAPS = np.geomspace(0.05, 8.0, 400)
TEMPS = np.linspace(10.0, 35.0, 251)


def model_peak(prob, shared, gap, ser, T, t_max, pad=15.0):
    tt = np.linspace(0.0, t_max + pad, 1201)
    try:
        v = E.mech_cold(prob, shared, gap, E.ser_at(ser, T, times=tt), T)
    except (RuntimeError, ValueError):
        return np.nan
    if not np.all(np.isfinite(v)) or np.ptp(v) <= 0.01 * max(np.max(np.abs(v)), 1e-12):
        return np.nan
    return float(tt[int(np.nanargmax(v))])


def nearest(values, peak_of, target, prefer):
    """Grid search, then bisection inside the first bracket that straddles the target."""
    peaks = np.array([peak_of(v) for v in values])
    d = peaks - target
    ad = np.abs(d)
    ties = np.where(np.isclose(ad, np.nanmin(ad)))[0]
    best_i = int(ties[np.argmin(np.abs(values[ties] - prefer))])
    best_v, best_miss = values[best_i], abs(d[best_i])
    for i in range(len(values) - 1):
        if np.isfinite(d[i]) and np.isfinite(d[i + 1]) and d[i] * d[i + 1] < 0:
            lo, hi, dlo = values[i], values[i + 1], d[i]
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                dm = peak_of(mid) - target
                if not np.isfinite(dm):
                    break
                if abs(dm) < best_miss or (abs(dm) == best_miss and abs(mid - prefer) < abs(best_v - prefer)):
                    best_v, best_miss = mid, abs(dm)
                if dm * dlo < 0:
                    hi = mid
                else:
                    lo, dlo = mid, dm
    return float(best_v), float(best_miss), [float(np.nanmin(peaks)), float(np.nanmax(peaks))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    a = ap.parse_args()
    series_all = F.load_series(sets_mt.SETS["primary"])
    by_id = {s["id"]: s for s in series_all}
    oracle = pd.read_csv(OUT / f"oracle_onset_{a.tag}.csv").set_index("series")
    rows = []
    for p in sorted(OUT.glob(f"lolo_{a.tag}_P*.json")):
        fold = json.loads(p.read_text())
        prob, x = D.rebuild(fold, series_all)
        shared, _, _ = prob.unpack(x)
        for sid in fold["test"]:
            ser = by_id[sid]
            frows = [r for r in fold["rows"] if r["series"] == sid]
            r = frows[len(frows) // 2]
            T, gap0 = r["T"], r["pooled_gap"]
            obs_peak = float(ser["t"][int(np.argmax(ser["y"]))])
            t_max = float(ser["t"].max())
            g_star, g_miss, g_rng = nearest(GAPS, lambda g: model_peak(prob, shared, g, ser, T, t_max), obs_peak, gap0)
            T_star, T_miss, T_rng = nearest(TEMPS, lambda tc: model_peak(prob, shared, gap0, ser, tc, t_max),
                                            obs_peak, T)
            sc = lambda pred: E.shape(ser["y"], pred, ser["c"])
            rows.append({"held": fold["held"], "series": sid, "obs_peak_day": obs_peak, "temp_stated": ser["temp_stated"],
                         "T_used": T, "pooled_gap": gap0, "oracle_gap": g_star, "gap_peak_miss_d": g_miss,
                         "gap_peak_range": g_rng, "oracle_T": T_star, "T_peak_miss_d": T_miss, "T_peak_range": T_rng,
                         "model_cold": sc(E.mech_cold(prob, shared, gap0, ser, T)),
                         "model_oracle_f0": sc(E.mech_cold(prob, shared, g_star, ser, T)),
                         "model_oracle_T": sc(E.mech_cold(prob, shared, gap0, ser, T_star)),
                         "model_oracle_shift": float(oracle.loc[sid, "model_oracle"]),
                         "sitar_cold": float(oracle.loc[sid, "sitar_cold"]),
                         "sitar_oracle_shift": float(oracle.loc[sid, "sitar_oracle"]),
                         "flat": float(oracle.loc[sid, "flat"])})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"oracle_f0_{a.tag}.csv", index=False)
    cols = ["model_cold", "model_oracle_f0", "model_oracle_T", "model_oracle_shift", "sitar_cold",
            "sitar_oracle_shift", "flat"]
    lab = df.groupby("held")[cols].mean()
    print(df.drop(columns=["gap_peak_range", "T_peak_range"]).round(3).to_string())
    print(lab.round(3).to_string())
    print("mean over labs:", lab.mean().round(3).to_dict())
    print("pooled series:", df[cols].mean().round(3).to_dict())
    (OUT / f"oracle_f0_{a.tag}.json").write_text(json.dumps(
        {"by_lab": lab.round(4).to_dict(orient="index"), "mean_over_labs": lab.mean().round(4).to_dict(),
         "pooled_series": df[cols].mean().round(4).to_dict()}, indent=1))


if __name__ == "__main__":
    main()
