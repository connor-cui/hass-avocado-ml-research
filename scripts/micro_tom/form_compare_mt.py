"""Timing-removed ("form") shape scores for the mechanistic cold forecast and the SITAR cold forecast, side by side
(development data only). Each forecast is shifted in time (+-6 d, step 0.1 d) to its best shape score; the
remaining score is its form error, the rest is timing. Uses the middle grid temperature for unstated temperatures,
as in diagnostics_mt.py. The SITAR template is refitted per fold with the same rule and seed as the evaluator, and
the refit is checked against the stored cold score.

    python -I scripts/micro_tom/form_compare_mt.py --tag lolo_primary_mt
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


def shifted(fun, ser, T, allow_negative=False):
    """fun evaluated on arbitrary times. With allow_negative (SITAR: the template is defined on its own axis) times
    are passed as they are; otherwise (the ODE starts at t = 0) earlier times take the t = 0 value."""
    def f(tt):
        tt = np.asarray(tt, float)
        if allow_negative:
            s2 = dict(ser)
            s2["t"] = tt
            return np.asarray(fun(s2, T), float)
        ok = tt >= 0
        s2 = dict(ser)
        s2["t"] = np.r_[0.0, tt[ok]]
        v = np.asarray(fun(s2, T), float)
        out = np.empty(len(tt))
        out[ok] = v[1:]
        out[~ok] = v[0]
        return out
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    ap.add_argument("--max-shift", type=float, default=6.0)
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
            mech = shifted(lambda s2, T_, gap=gap: E.mech_cold(prob, shared, gap, s2, T_), ser, T)
            sitf = shifted(lambda s2, T_: E.sitar_cold(sit, trax, s2, T_)[0], ser, T, allow_negative=True)
            out = {"held": fold["held"], "series": sid, "T": T}
            for name, fun in [("mech", mech), ("sitar", sitf)]:
                total = E.shape(ser["y"], fun(ser["t"]), ser["c"])
                form, sh, _ = D.timing_form(ser["t"], ser["y"], fun, ser["c"], a.max_shift)
                out.update({f"{name}_total": total, f"{name}_form": form, f"{name}_timing": total - form,
                            f"{name}_shift_d": sh})
            out["sitar_total_stored"] = r["sitar_cold_shape"]
            rows.append(out)
    df = pd.DataFrame(rows)
    suffix = "" if a.max_shift == 6.0 else f"_shift{a.max_shift:g}"
    df.to_csv(OUT / f"form_compare_{a.tag}{suffix}.csv", index=False)
    lab = df.groupby("held")[["mech_total", "sitar_total", "mech_form", "sitar_form"]].mean()
    print(df.round(3).to_string())
    print(lab.round(3).to_string())
    print("mean over labs:", lab.mean().round(3).to_dict())
    print("max |sitar refit - stored|:", float(np.max(np.abs(df["sitar_total"] - df["sitar_total_stored"]))))


if __name__ == "__main__":
    main()
