"""Amendment 1 scorer (replaces score_holdout.py's prediction lookup; rules unchanged). Predictions come from the
per-draw frozen grids: for observed temperatures T and reference Tref, each draw's milestone days are linearly
interpolated in temperature on the 0.5 C grid (D1) or read exactly (D2); r_pred = days(T)/days(Tref) per draw;
the interval is the UNION over the two chamber assumptions of the 5-95% draw quantiles; the central value is the
chamber-0.0 central run, interpolated the same way. HA/HB/HC rules and scored sets exactly as protocol_blind_holdout.json.
AI-written (Claude).  python score_holdout_v2.py -> results/score.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LN2 = math.log(2.0)
CH = (0.0, 0.1)


def load_grid(tag):
    z = np.load(HERE / f"frozen_grid_{tag}.npz")
    return dict(temps=z["temps"], keys=list(z["keys"]), **{k: z[k] for k in z.files if k not in ("temps", "keys")})


def days_at(arr, temps, T):
    """arr (..., temp) -> value at T by linear interpolation along the last axis (exact on grid points)."""
    if T < temps[0] - 1e-9 or T > temps[-1] + 1e-9:
        raise ValueError(f"{T} C outside the frozen grid")
    j = np.searchsorted(temps, T)
    if j < len(temps) and abs(temps[j] - T) < 1e-9:
        return arr[..., j]
    w = (T - temps[j - 1]) / (temps[j] - temps[j - 1])
    return (1 - w) * arr[..., j - 1] + w * arr[..., j]


def predict(g, T, Tref, key):
    k = g["keys"].index(key)
    temps = g["temps"]
    cen = g["central_c0.0"][:, k]
    rp = float(days_at(cen, temps, T) / days_at(cen, temps, Tref))
    los, his = [], []
    for c in CH:
        D = g[f"draws_c{c}"][:, :, k]                      # (draw, temp)
        r = days_at(D, temps, T) / days_at(D, temps, Tref)
        r = r[np.isfinite(r)]
        los.append(np.quantile(r, 0.05))
        his.append(np.quantile(r, 0.95))
    return rp, (float(min(los)), float(max(his)))


def obs_days(e, which):
    a, b = e.get("A"), e.get("B")
    if which in ("A", "B"):
        return e.get(which)
    if a is None and b is None:
        return None
    return a if b is None else (b if a is None else 0.5 * (a + b))


def score(g, ext, temps, key, which):
    Tref = float(ext["reference_T_C"])
    d_ref = obs_days(ext["days_to_ripe"][f"{Tref:g}"], which)
    rows = []
    for T in temps:
        e = ext["days_to_ripe"][f"{T:g}"]
        d = obs_days(e, which)
        rp, (lo, hi) = predict(g, T, Tref, key)
        row = dict(T_C=T, ratio_pred_central=rp, interval90=[lo, hi])
        if d is None or d_ref is None:
            row.update(observed=None, note="did not ripen or missing")
        else:
            ro = d / d_ref
            ep, eb, eq = abs(math.log(ro / rp)), abs(math.log(ro)), abs(math.log(ro) - (Tref - T) / 10 * LN2)
            row.update(observed=ro, inside=bool(lo <= ro <= hi), err_phys=ep, err_blind=eb, err_q10=eq,
                       phys_beats_blind=bool(ep < eb), phys_beats_q10=bool(ep < eq))
        rows.append(row)
    sc = [r for r in rows if r.get("observed") is not None]
    n = len(sc)
    need = math.ceil(0.75 * n) if n else 0
    n_in, n_win = sum(r["inside"] for r in sc), sum(r["phys_beats_blind"] for r in sc)
    mean = lambda k: float(np.mean([r[k] for r in sc])) if n else float("nan")
    mp, mb, mq = mean("err_phys"), mean("err_blind"), mean("err_q10")
    HA = "PASS" if n and n_in >= need else ("FALSIFIED" if n and n_in < n / 2 else ("MIXED" if n else "NO DATA"))
    HB = "PASS" if n and n_win >= need and mp < mb else ("FAIL" if n else "NO DATA")
    return dict(rows=rows, n_scored=n, n_inside=n_in, n_phys_beats_blind=n_win, mean_err_phys=mp, mean_err_blind=mb,
                mean_err_q10=mq, n_phys_beats_q10=sum(r["phys_beats_q10"] for r in sc), HA=HA, HB=HB)


def main():
    ext = json.loads((HERE / "extracted.json").read_text(encoding="utf-8"))
    out = dict(protocol="protocol_blind_holdout.json + amendment_1", note="Scored once, after frozen grids and extraction were committed.")
    for ds in ("D1", "D2"):
        if ds not in ext:
            out[ds] = "not available"
            continue
        g = load_grid(ds)
        Tref = float(ext[ds]["reference_T_C"])
        allT = sorted(float(t) for t in ext[ds]["days_to_ripe"] if float(t) != Tref)
        sets = ({"primary": [t for t in allT if 10 <= t <= 25], "extended": [t for t in allT if 5 <= t < 30],
                 "high_temperature_check": [t for t in allT if t >= 30]} if ds == "D1" else {"D2": allT})
        out[ds] = {s: {w: {k: score(g, ext[ds], ts, k, w) for k in ("firmness_below_15N_day", "firmness_half_day")}
                       for w in ("mean", "A", "B")} for s, ts in sets.items()}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "score.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for ds in ("D1", "D2"):
        if isinstance(out.get(ds), dict):
            for s, v in out[ds].items():
                r = v["mean"]["firmness_below_15N_day"]
                print(ds, s, "n", r["n_scored"], "inside", r["n_inside"], "HA", r["HA"], "| beats blind", r["n_phys_beats_blind"],
                      "| mean err phys/blind/Q10 %.3f/%.3f/%.3f" % (r["mean_err_phys"], r["mean_err_blind"], r["mean_err_q10"]), "HB", r["HB"])


if __name__ == "__main__":
    main()
