"""Score blind holdout 4 (protocol_holdout4.json). Written and hashed BEFORE extraction. AI-written (Claude).
  python score_holdout4.py -> results/score4.json
Input extracted4.json: {"y1990": {"<store C>": {"<weeks>": days or null}}, "y1991": {"<occasion>": {"<store C>": days or null}}}
"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CH = ("0.0", "0.1")
S0, R6 = 15.0, 0.5


def load():
    z = np.load(HERE / "frozen_holdout4.npz")
    Ts = [f"{t:g}" for t in z["store_T"]]
    Ws = [f"{int(w)}" for w in z["weeks"]]
    cen = {T: {w: float(z["central_c0.0"][i, j]) for j, w in enumerate(Ws)} for i, T in enumerate(Ts)}
    dr = {c: {T: {w: z[f"draws_c{c}"][i, j] for j, w in enumerate(Ws)} for i, T in enumerate(Ts)} for c in CH}
    return cen, dr


def emp(T, w):
    return max(S0 - R6 * 2 ** ((float(T) - 6.0) / 10) * 7 * int(w), 0.5)


def model_ratio(cen, dr, num, den):
    c_n, c_d = cen[num[0]][num[1]], cen[den[0]][den[1]]
    central = c_n / c_d if (c_n > 0.1 and c_d > 0.1) else math.nan
    los, his, undef = [], [], []
    for ch in CH:
        a, b = dr[ch][num[0]][num[1]], dr[ch][den[0]][den[1]]
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where((a > 0.1) & (b > 0.1), a / b, np.nan)
        ok = r[np.isfinite(r)]
        undef.append(float(1 - ok.size / r.size))
        if ok.size:
            los.append(float(np.quantile(ok, 0.05)))
            his.append(float(np.quantile(ok, 0.95)))
    return dict(central=central, lo=min(los) if los else math.nan, hi=max(his) if his else math.nan, share_undefined=undef)


def row(cen, dr, obs, num, den, label):
    m = model_ratio(cen, dr, num, den)
    e = emp(*num) / emp(*den)
    r = dict(target=label, model=m["central"], model_interval=[m["lo"], m["hi"]], share_undefined=m["share_undefined"], EMP_1992=e, BLIND=1.0)
    on, od = obs(*num), obs(*den)
    if on and od:
        o = on / od
        r["obs"] = o
        y = math.log(o)
        r["abs_err"] = {"M0 FACTOR": abs(y - math.log(m["central"])) if m["central"] == m["central"] else None,
                        "BLIND": abs(y), "EMP-1992": abs(y - math.log(e))}
        r["obs_below_model"] = bool(y < math.log(m["central"])) if m["central"] == m["central"] else None
        r["inside90"] = bool(m["lo"] <= o <= m["hi"]) if m["lo"] == m["lo"] else None
    return r


def mae(rows, k):
    v = [r["abs_err"][k] for r in rows if "abs_err" in r and r["abs_err"][k] is not None]
    return (float(np.mean(v)), len(v)) if v else (None, 0)


def main():
    cen, dr = load()
    ex = json.loads((HERE / "extracted4.json").read_text(encoding="utf-8"))
    y90 = ex.get("y1990", {})
    obs = lambda T, w: y90.get(T, {}).get(w)
    res = dict(protocol="protocol_holdout4.json", P1=[], P2=[], S1=[], S2=[], S3=[])
    for T in ("4", "6", "10"):
        for w in ("3", "4", "5"):
            res["P1"].append(row(cen, dr, obs, (T, w), (T, "2"), f"SL({T}C,{w}wk)/SL({T}C,2wk)"))
    for T in ("4", "10"):
        for w in ("2", "3", "4", "5"):
            res["P2"].append(row(cen, dr, obs, (T, w), ("6", w), f"SL({T}C,{w}wk)/SL(6C,{w}wk)"))
    for T in ("0", "2"):
        for w in ("3", "4", "5"):
            res["S1"].append(row(cen, dr, obs, (T, w), (T, "2"), f"SL({T}C,{w}wk)/SL({T}C,2wk)"))
        for w in ("2", "3", "4", "5"):
            res["S1"].append(row(cen, dr, obs, (T, w), ("6", w), f"SL({T}C,{w}wk)/SL(6C,{w}wk)"))
    for occ, d in ex.get("y1991", {}).items():
        o91 = lambda T, w, d=d: d.get(T) if w == "3" else None
        for T in ("2", "4"):
            res["S2"].append(row(cen, dr, o91, (T, "3"), ("6", "3"), f"1991 {occ}: SL({T}C,3wk)/SL(6C,3wk)"))
    for T in y90:
        for w, v in y90[T].items():
            if v is not None and T in cen and w in cen[T]:
                res["S3"].append(dict(cell=f"{T}C,{w}wk", obs_days=v, model_days=cen[T][w], EMP_1992_days=emp(T, w)))
    dec = {}
    p1 = [r for r in res["P1"] if "obs" in r]
    res["P1_MAE"] = {k: mae(res["P1"], k) for k in ("M0 FACTOR", "BLIND", "EMP-1992")}
    res["P2_MAE"] = {k: mae(res["P2"], k) for k in ("M0 FACTOR", "BLIND", "EMP-1992")}
    if len(p1) < 5:
        dec["H1"] = dec["P1"] = f"VOID ({len(p1)} P1 cells reported)"
    else:
        below = [r["obs_below_model"] for r in p1 if r["obs_below_model"] is not None]
        k, n = sum(below), len(below)
        scaled = k * 9 / n if n else 0
        dec["H1"] = dict(obs_below_model=k, of=n, verdict="CONFIRMED" if scaled >= 6 else ("REFUTED" if scaled <= 3 else "MIXED"))
        m0, bl, em = (res["P1_MAE"][x][0] for x in ("M0 FACTOR", "BLIND", "EMP-1992"))
        dec["P1"] = "ADEQUATE" if (m0 is not None and m0 < bl and m0 < em) else "NOT ADEQUATE"
    m0, bl, em = (res["P2_MAE"][x][0] for x in ("M0 FACTOR", "BLIND", "EMP-1992"))
    dec["P2"] = "VOID" if m0 is None else ("ADEQUATE" if (m0 < bl and m0 < em) else "NOT ADEQUATE")
    for fam in ("P1", "P2"):
        ins = [r["inside90"] for r in res[fam] if r.get("inside90") is not None]
        dec[f"{fam}_coverage90"] = (float(np.mean(ins)), len(ins)) if ins else None
    res["decisions"] = dec
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "score4.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    print(json.dumps(dict(P1_MAE=res["P1_MAE"], P2_MAE=res["P2_MAE"], decisions=dec), indent=1, default=float))


if __name__ == "__main__":
    main()
