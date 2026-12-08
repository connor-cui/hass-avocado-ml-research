"""Score the blind holdout test (protocol_blind_holdout.json). Reads frozen_D1.json, frozen_D2.json and extracted.json.
extracted.json format: {"D1": {"reference_T_C": 20.0, "days_to_ripe": {"<T>": {"A": d or null, "B": d or null}}}, "D2": {...}}
(null = did not ripen). AI-written (Claude).   python score_holdout.py -> results/score.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LN2 = math.log(2.0)


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def obs_days(entry, which):
    a, b = entry.get("A"), entry.get("B")
    if which == "A":
        return a
    if which == "B":
        return b
    if a is None or b is None:
        return None if (a is None and b is None) else (a if b is None else b)
    return 0.5 * (a + b)


def interval(frozen, T, key):
    lo = min(frozen["monte_carlo"][c][T][key]["q05"] for c in ("chamber_0.0_uL_L", "chamber_0.1_uL_L"))
    hi = max(frozen["monte_carlo"][c][T][key]["q95"] for c in ("chamber_0.0_uL_L", "chamber_0.1_uL_L"))
    return lo, hi


def score(frozen, ext, temps, key, which):
    Tref = float(ext["reference_T_C"])
    d_ref = obs_days(ext["days_to_ripe"][f"{Tref:g}"], which)
    rows = []
    for T in temps:
        e = ext["days_to_ripe"].get(f"{T:g}")
        d = obs_days(e, which) if e is not None else None
        Tk = f"T{T:g}"
        rp = frozen["central"]["chamber_0.0_uL_L"]["ratio_to_ref"][Tk][key]
        lo, hi = interval(frozen, Tk, key)
        row = dict(T_C=T, ratio_pred_central=rp, interval90=[lo, hi])
        if d is None or d_ref is None:
            row.update(observed=None, note="did not ripen or missing")
        else:
            ro = d / d_ref
            ep, eb = abs(math.log(ro) - math.log(rp)), abs(math.log(ro))
            eq = abs(math.log(ro) - (Tref - T) / 10 * LN2)
            row.update(observed=ro, inside=bool(lo <= ro <= hi), err_phys=ep, err_blind=eb, err_q10=eq,
                       phys_beats_blind=bool(ep < eb), phys_beats_q10=bool(ep < eq))
        rows.append(row)
    sc = [r for r in rows if r.get("observed") is not None]
    n = len(sc)
    need = math.ceil(0.75 * n) if n else 0
    n_in = sum(r["inside"] for r in sc)
    n_win = sum(r["phys_beats_blind"] for r in sc)
    mp = float(np.mean([r["err_phys"] for r in sc])) if n else float("nan")
    mb = float(np.mean([r["err_blind"] for r in sc])) if n else float("nan")
    mq = float(np.mean([r["err_q10"] for r in sc])) if n else float("nan")
    HA = "PASS" if n and n_in >= need else ("FALSIFIED" if n and n_in < n / 2 else ("MIXED" if n else "NO DATA"))
    HB = "PASS" if n and n_win >= need and mp < mb else ("FAIL" if n else "NO DATA")
    return dict(rows=rows, n_scored=n, n_inside=n_in, n_phys_beats_blind=n_win, mean_err_phys=mp, mean_err_blind=mb,
                mean_err_q10=mq, n_phys_beats_q10=sum(r["phys_beats_q10"] for r in sc), HA=HA, HB=HB)


def main():
    ext = load("extracted.json")
    out = dict(protocol="protocol_blind_holdout.json", note="Scored once, after the frozen predictions and the extraction were committed.")
    for ds, fz in (("D1", "frozen_D1.json"), ("D2", "frozen_D2.json")):
        if ds not in ext or not (HERE / fz).exists():
            out[ds] = "not available"
            continue
        frozen = load(fz)
        Tref = float(ext[ds]["reference_T_C"])
        allT = [t for t in frozen["temperatures_C"] if t != Tref]
        sets = ({"primary": [t for t in allT if 10 <= t <= 25], "extended": [t for t in allT if 5 <= t < 30],
                 "high_temperature_check": [t for t in allT if t >= 30]} if ds == "D1" else {"D2": allT})
        out[ds] = {}
        for sname, temps in sets.items():
            out[ds][sname] = {w: {k: score(frozen, ext[ds], temps, k, w) for k in ("firmness_below_15N_day", "firmness_half_day")}
                              for w in ("mean", "A", "B")}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "score.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for ds in ("D1", "D2"):
        if isinstance(out.get(ds), dict):
            for sname, v in out[ds].items():
                r = v["mean"]["firmness_below_15N_day"]
                print(ds, sname, "n", r["n_scored"], "inside", r["n_inside"], "HA", r["HA"], "| phys beats blind", r["n_phys_beats_blind"],
                      "mean err phys/blind/q10 %.3f/%.3f/%.3f" % (r["mean_err_phys"], r["mean_err_blind"], r["mean_err_q10"]), "HB", r["HB"])


if __name__ == "__main__":
    main()
