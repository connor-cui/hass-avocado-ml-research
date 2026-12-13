"""How accurate must a harvest-maturity (onset) measure be? (exploratory; design in the deviations log, 2026-12-13).
The oracle-onset shift is perturbed by e ~ N(0, s^2) and the expected shape score is taken over draws.

    python -I scripts/micro_tom/onset_precision_mt.py --tag lolo_primary_mt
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
from form_compare_mt import shifted  # noqa: E402
from oracle_onset_mt import peak_day  # noqa: E402
from model.micro_tom import diagnostics_mt as D  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"
SEED = 20261211
SDS = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    ap.add_argument("--draws", type=int, default=200)
    a = ap.parse_args()
    rng = np.random.default_rng(SEED)
    series_all = F.load_series(sets_mt.SETS["primary"])
    by_id = {s["id"]: s for s in series_all}
    rows = []
    for p in sorted(OUT.glob(f"lolo_{a.tag}_P*.json")):
        fold = json.loads(p.read_text())
        prob, x = D.rebuild(fold, series_all)
        shared, _, _ = prob.unpack(x)
        train = [s for s in series_all if s["id"] in fold["train"]]
        trax = E.with_axis(train)
        sit = E.fit_sitar_rule(trax)
        for sid in fold["test"]:
            ser = by_id[sid]
            frows = [r for r in fold["rows"] if r["series"] == sid]
            r = frows[len(frows) // 2]
            T, gap = r["T"], r["pooled_gap"]
            obs_peak = float(ser["t"][int(np.argmax(ser["y"]))])
            funs = {"model": lambda s2, T_, gap=gap: E.mech_cold(prob, shared, gap, s2, T_),
                    "sitar": lambda s2, T_: E.sitar_cold(sit, trax, s2, T_)[0]}
            base = {k: shifted(f, ser, T) for k, f in funs.items()}
            sh = {k: obs_peak - peak_day(b, float(ser["t"].max())) for k, b in base.items()}
            cold = {k: E.shape(ser["y"], b(ser["t"]), ser["c"]) for k, b in base.items()}
            flat = E.naive_shape(ser["y"], ser["c"])
            for sd in SDS:
                e = rng.normal(0.0, sd, a.draws) if sd > 0 else np.zeros(1)
                row = {"held": fold["held"], "series": sid, "sd_days": sd, "flat": flat}
                for k, b in base.items():
                    v = np.array([E.shape(ser["y"], b(ser["t"] - sh[k] - ei), ser["c"]) for ei in e])
                    row[k] = float(np.nanmean(v)) if np.isfinite(v).any() else np.nan
                    row[f"{k}_failed"] = int(np.sum(~np.isfinite(v)))
                    row[f"{k}_cold"] = cold[k]
                rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"onset_precision_{a.tag}.csv", index=False)
    cols = ["model", "sitar", "flat", "model_cold", "sitar_cold"]
    lab = df.groupby(["sd_days", "held"])[cols].mean()
    summ = lab.groupby("sd_days").mean()
    summ["n_series_model"] = df.groupby("sd_days")["model"].count()
    summ["n_series_sitar"] = df.groupby("sd_days")["sitar"].count()
    summ["failed_draws"] = df.groupby("sd_days")[["model_failed", "sitar_failed"]].sum().sum(axis=1)
    summ["model_minus_sitar"] = summ["model"] - summ["sitar"]
    print(lab.round(3).to_string())
    print("mean over labs:\n", summ.round(3).to_string())
    (OUT / f"onset_precision_{a.tag}.json").write_text(json.dumps(
        {"mean_over_labs": {str(k): v for k, v in summ.round(4).to_dict(orient="index").items()},
         "by_lab": {f"{k}|{h}": v for (k, h), v in lab.round(4).to_dict(orient="index").items()},
         "draws": a.draws, "seed": SEED}, indent=1))


if __name__ == "__main__":
    main()
