"""Rate oracles (exploratory; design in the deviations log, 2026-12-13). With the pooled cold-start gap kept, one
rate (kclim_ref, Vmax, Km_clim) or a uniform time stretch moves so the model's peak day is nearest the observed one.
Compared with oracle f0, which moves only the initial climacteric state.

    python -I scripts/micro_tom/oracle_rates_mt.py --tag lolo_primary_mt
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
sys.path.insert(0, str(ROOT / "scripts" / "micro_tom"))
from oracle_f0_mt import model_peak, nearest  # noqa: E402
from model.micro_tom import diagnostics_mt as D  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"
FACTORS = np.geomspace(0.05, 20.0, 400)
RATES = ["kclim_ref", "Vmax", "Km_clim"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    a = ap.parse_args()
    series_all = F.load_series(sets_mt.SETS["primary"])
    by_id = {s["id"]: s for s in series_all}
    f0tab = pd.read_csv(OUT / f"oracle_f0_{a.tag}.csv").set_index("series")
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
            y, c = ser["y"], ser["c"]
            obs_peak = float(ser["t"][int(np.argmax(y))])
            t_max = float(ser["t"].max())
            row = {"held": fold["held"], "series": sid, "obs_peak_day": obs_peak,
                   "model_cold": E.shape(y, E.mech_cold(prob, shared, gap0, ser, T), c),
                   "model_oracle_f0": float(f0tab.loc[sid, "model_oracle_f0"]),
                   "flat": float(f0tab.loc[sid, "flat"])}
            for name in RATES:
                def with_rate(fac, name=name):
                    sh = dict(shared)
                    sh[name] = shared[name] * fac
                    return sh
                fac, miss, _ = nearest(FACTORS, lambda f: model_peak(prob, with_rate(f), gap0, ser, T, t_max),
                                       obs_peak, 1.0)
                try:
                    sc = E.shape(y, E.mech_cold(prob, with_rate(fac), gap0, ser, T), c)
                except (RuntimeError, ValueError):
                    sc = np.nan
                row.update({f"{name}_factor": fac, f"{name}_miss_d": miss, f"oracle_{name}": sc})
            cold_peak = model_peak(prob, shared, gap0, ser, T, t_max)
            stretch = cold_peak / obs_peak
            s2 = E.ser_at(ser, T, times=ser["t"] * stretch)
            row.update({"stretch_factor": stretch,
                        "oracle_stretch": E.shape(y, E.mech_cold(prob, shared, gap0, s2, T), c)})
            rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"oracle_rates_{a.tag}.csv", index=False)
    cols = ["model_cold", "model_oracle_f0"] + [f"oracle_{n}" for n in RATES] + ["oracle_stretch", "flat"]
    lab = df.groupby("held")[cols].mean()
    print(df.round(3).to_string())
    print(lab.round(3).to_string())
    print("mean over labs:", lab.mean().round(3).to_dict())
    print("pooled series:", df[cols].mean().round(3).to_dict())
    (OUT / f"oracle_rates_{a.tag}.json").write_text(json.dumps(
        {"by_lab": lab.round(4).to_dict(orient="index"), "mean_over_labs": lab.mean().round(4).to_dict(),
         "pooled_series": df[cols].mean().round(4).to_dict()}, indent=1))


if __name__ == "__main__":
    main()
