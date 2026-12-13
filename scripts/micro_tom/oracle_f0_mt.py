"""Oracle f0 (exploratory; design in the deviations log, 2026-12-13): kinetics fixed, only the cold-start gap moves,
chosen so the model's peak day is nearest the observed peak day. Separates the onset state from the kinetics.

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
GAPS = np.linspace(0.05, 8.0, 121)


def model_peak(prob, shared, gap, ser, T, t_max, pad=15.0):
    tt = np.linspace(0.0, t_max + pad, 601)
    s = E.ser_at(ser, T, times=tt)
    try:
        v = E.mech_cold(prob, shared, gap, s, T)
    except (RuntimeError, ValueError):
        return np.nan
    return float(tt[int(np.nanargmax(v))]) if np.all(np.isfinite(v)) else np.nan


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
            peaks = np.array([model_peak(prob, shared, g, ser, T, t_max) for g in GAPS])
            err = np.abs(peaks - obs_peak)
            best = np.nanmin(err)
            cand = np.where(np.isclose(err, best))[0]
            g_star = float(GAPS[cand[np.argmin(np.abs(GAPS[cand] - gap0))]])
            rows.append({"held": fold["held"], "series": sid, "obs_peak_day": obs_peak,
                         "pooled_gap": gap0, "oracle_gap": g_star,
                         "peak_range": [float(np.nanmin(peaks)), float(np.nanmax(peaks))],
                         "peak_miss_d": float(best), "unreachable": bool(best > 1.0),
                         "model_cold": E.shape(ser["y"], E.mech_cold(prob, shared, gap0, ser, T), ser["c"]),
                         "model_oracle_f0": E.shape(ser["y"], E.mech_cold(prob, shared, g_star, ser, T), ser["c"]),
                         "model_oracle_shift": float(oracle.loc[sid, "model_oracle"]),
                         "sitar_oracle_shift": float(oracle.loc[sid, "sitar_oracle"]),
                         "flat": float(oracle.loc[sid, "flat"])})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"oracle_f0_{a.tag}.csv", index=False)
    cols = ["model_cold", "model_oracle_f0", "model_oracle_shift", "sitar_oracle_shift", "flat"]
    lab = df.groupby("held")[cols].mean()
    print(df.drop(columns="peak_range").round(3).to_string())
    print(lab.round(3).to_string())
    print("mean over labs:", lab.mean().round(3).to_dict())
    print("pooled series:", df[cols].mean().round(3).to_dict())
    (OUT / f"oracle_f0_{a.tag}.json").write_text(json.dumps(
        {"by_lab": lab.round(4).to_dict(orient="index"), "mean_over_labs": lab.mean().round(4).to_dict(),
         "pooled_series": df[cols].mean().round(4).to_dict()}, indent=1))


if __name__ == "__main__":
    main()
