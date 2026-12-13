"""Oracle-onset upper bound (exploratory; design in the deviations log, 2026-12-13): each cold forecast is shifted so
its peak day equals the observed peak day, as if harvest maturity were known exactly. The shift is set by the peak,
not tuned to the score.

    python -I scripts/micro_tom/oracle_onset_mt.py --tag lolo_primary_mt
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
from model.micro_tom import diagnostics_mt as D  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"


def peak_day(fun, t_max, pad=15.0):
    tt = np.linspace(0.0, t_max + pad, 801)
    v = fun(tt)
    return float(tt[int(np.nanargmax(v))])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    a = ap.parse_args()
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
            j = int(np.argmax(ser["y"]))
            obs_peak = float(ser["t"][j])
            out = {"held": fold["held"], "series": sid, "obs_peak_day": obs_peak,
                   "obs_peak_at_edge": bool(j == 0 or j == len(ser["y"]) - 1), "flat": E.naive_shape(ser["y"], ser["c"])}
            funs = {"model": lambda s2, T_, gap=gap: E.mech_cold(prob, shared, gap, s2, T_),
                    "sitar": lambda s2, T_: E.sitar_cold(sit, trax, s2, T_)[0]}
            for name, f in funs.items():
                base = shifted(f, ser, T, allow_negative=(name == "sitar"))
                pk = peak_day(base, float(ser["t"].max()))
                sh = obs_peak - pk
                cold = E.shape(ser["y"], base(ser["t"]), ser["c"])
                orac = E.shape(ser["y"], base(ser["t"] - sh), ser["c"])
                out.update({f"{name}_cold": cold, f"{name}_oracle": orac, f"{name}_pred_peak_day": pk,
                            f"{name}_shift_d": sh})
            rows.append(out)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"oracle_onset_{a.tag}.csv", index=False)
    lab = df.groupby("held")[["model_cold", "model_oracle", "sitar_cold", "sitar_oracle", "flat"]].mean()
    summ = lab.mean()
    print(df.round(3).to_string())
    print(lab.round(3).to_string())
    print("mean over labs:", summ.round(3).to_dict())
    (OUT / f"oracle_onset_{a.tag}.json").write_text(json.dumps(
        {"by_lab": lab.round(4).to_dict(orient="index"), "mean_over_labs": summ.round(4).to_dict()}, indent=1))


if __name__ == "__main__":
    main()
