"""Score blind holdout 3 (protocol_holdout3.json). Written and hashed BEFORE extraction. AI-written (Claude).
  python score_holdout3.py -> results/score3.json
Input extracted3.json: {"shelf_life_days": {"<hold C>": {"<ripening C>": days, ...}, ...}, ...} (merged reads).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "hass_temperature_eval"
sys.path.insert(0, str(EVAL))
sys.path.insert(0, str(HERE.parent / "hass_blind_holdout"))
import eval_all as E  # noqa: E402
import refine_models as R  # noqa: E402
import run_lodo as RL  # noqa: E402
import hardest_baseline as H  # noqa: E402

K = 2  # index of firmness_below_15N_day
CH = ("0.0", "0.1")


def load():
    z = np.load(HERE / "frozen_holdout3.npz")
    out = {}
    for h in ("6", "15", "20", "25"):
        temps = [f"{t:g}" for t in z[f"hold{h}_temps"]]
        out[h] = {c: dict(central=dict(zip(temps, z[f"hold{h}_central_c{c}"][:, K])),
                          draws={t: z[f"hold{h}_draws_c{c}"][:, j, K] for j, t in enumerate(temps)}) for c in CH}
    return out


def model_ratio(fz, num, den):
    """num/den = (hold, T) cells. Central (chamber 0.0) and union 90% interval over chambers; nan where a day count is 0."""
    def safe(a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where((a > 0) & (b > 0), a / b, np.nan)
        return r
    c = float(safe(fz[num[0]]["0.0"]["central"][num[1]], fz[den[0]]["0.0"]["central"][den[1]]))
    los, his, alld, share_undef = [], [], [], []
    for ch in CH:
        r = safe(fz[num[0]][ch]["draws"][num[1]], fz[den[0]][ch]["draws"][den[1]])
        ok = r[np.isfinite(r)]
        share_undef.append(float(1 - ok.size / r.size))
        if ok.size:
            los.append(np.quantile(ok, 0.05)); his.append(np.quantile(ok, 0.95)); alld.append(ok)
    return dict(central=c, lo=float(min(los)) if los else math.nan, hi=float(max(his)) if his else math.nan,
                draws=np.concatenate(alld) if alld else None, share_undefined=share_undef)


def err(obs, pred):
    return abs(math.log(obs) - math.log(pred)) if (obs and pred and pred > 0 and math.isfinite(pred)) else None


def interval_score(obs, lo, hi):
    y, l, u = math.log(obs), math.log(lo), math.log(hi)
    return (u - l) + 20 * max(l - y, 0) + 20 * max(y - u, 0)


def main():
    fz = load()
    sl = json.loads((HERE / "extracted3.json").read_text(encoding="utf-8"))["shelf_life_days"]
    obs = lambda h, t: sl.get(h, {}).get(t)
    train = RL.point_set()
    m1, m3 = R.m1_fit(train), R.m3_fit(train)
    fitEa = json.loads((HERE.parent / "hass_blind_holdout" / "results" / "hardest_baseline.json").read_text(encoding="utf-8"))["fitted_Ea_J_mol"]["FIT-T3"]
    h91 = {p["T"]: p["obs"] for p in E.collect() if p["dataset"] == "Hopkirk1994"}
    h91[18.0] = math.exp(math.log(h91[15.0]) * (20 - 18) / (20 - 15))
    res = dict(protocol="protocol_holdout3.json", P1=[], P2=[], S1=[])
    # P1
    for t in ("15", "18", "25"):
        o_num, o_den = obs("6", t), obs("6", "20")
        mr = model_ratio(fz, ("6", t), ("6", "20"))
        T = float(t)
        p = dict(factor=mr["central"], T=T, Tref=20.0, dataset="Hopkirk1992")
        m1p = m1(p)
        preds = {"M0 FACTOR": mr["central"], "M1 HIER-SENS": m1p["central"], "BLIND": 1.0,
                 "Q10=2": math.exp((20.0 - T) / 10 * math.log(2)), "FIT-T3": H.ratio(fitEa, T, 20.0),
                 "M3 THERMAL": m3(p)["central"], "HOPKIRK-1991": h91[T]}
        row = dict(target=f"SL({t}|6)/SL(20|6)", preds=preds, M0_interval=[mr["lo"], mr["hi"]], M1_interval=[m1p["lo"], m1p["hi"]])
        if o_num and o_den:
            o = o_num / o_den
            row.update(obs=o, abs_err={k: err(o, v) for k, v in preds.items()},
                       M0_inside=bool(mr["lo"] <= o <= mr["hi"]), M1_inside=bool(m1p["lo"] <= o <= m1p["hi"]),
                       M0_IS90=interval_score(o, mr["lo"], mr["hi"]), M1_IS90=interval_score(o, m1p["lo"], m1p["hi"]))
        res["P1"].append(row)
    # P2
    for t in ("15", "20", "25"):
        mr = model_ratio(fz, ("15", t), ("6", t))
        row = dict(target=f"SL({t}|15)/SL({t}|6)", preds={"M0 FACTOR": mr["central"], "BLIND": 1.0}, M0_interval=[mr["lo"], mr["hi"]],
                   share_undefined=mr["share_undefined"])
        if obs("15", t) and obs("6", t):
            o = obs("15", t) / obs("6", t)
            row.update(obs=o, abs_err={k: err(o, v) for k, v in row["preds"].items()},
                       direction_match=bool(np.sign(math.log(o)) == np.sign(math.log(mr["central"]))) if mr["central"] > 0 else None,
                       M0_inside=bool(mr["lo"] <= o <= mr["hi"]) if math.isfinite(mr["lo"]) else None)
        res["P2"].append(row)
    # S1
    pairs = [(("20", t), ("6", t)) for t in ("20", "25")] + [(("25", t), ("6", t)) for t in ("20", "25")] + \
            [((h, "25"), (h, "20")) for h in ("15", "20", "25")]
    for num, den in pairs:
        mr = model_ratio(fz, num, den)
        row = dict(target=f"SL({num[1]}|{num[0]})/SL({den[1]}|{den[0]})", model_central=mr["central"],
                   model_days=dict(num=float(fz[num[0]]["0.0"]["central"][num[1]]), den=float(fz[den[0]]["0.0"]["central"][den[1]])),
                   share_undefined=mr["share_undefined"], obs_num=obs(*num), obs_den=obs(*den))
        if obs(*num) and obs(*den) and mr["central"] > 0 and math.isfinite(mr["central"]):
            o = obs(*num) / obs(*den)
            row.update(obs=o, abs_err=err(o, mr["central"]), M0_inside=bool(mr["lo"] <= o <= mr["hi"]))
        res["S1"].append(row)
    # summaries and decisions
    def mae(rows, m):
        v = [r["abs_err"][m] for r in rows if "abs_err" in r and r["abs_err"].get(m) is not None]
        return (float(np.mean(v)), len(v)) if v else (None, 0)
    res["P1_MAE"] = {m: mae(res["P1"], m) for m in res["P1"][0]["preds"]}
    res["P2_MAE"] = {m: mae(res["P2"], m) for m in ("M0 FACTOR", "BLIND")}
    dec = {}
    m0, bl, h1 = res["P1_MAE"]["M0 FACTOR"][0], res["P1_MAE"]["BLIND"][0], res["P1_MAE"]["HOPKIRK-1991"][0]
    if m0 is None:
        dec["P1"] = "VOID (no P1 targets reported)"
    else:
        dec["P1"] = "TRANSFERS" if (m0 < bl and m0 <= h1 + 0.05) else "DOES NOT TRANSFER (by the frozen rule)"
        dec["P1_beats"] = {m: bool(m0 < v[0]) for m, v in res["P1_MAE"].items() if m != "M0 FACTOR" and v[0] is not None}
    dm = [r.get("direction_match") for r in res["P2"] if r.get("direction_match") is not None]
    if not dm:
        dec["P2"] = "VOID"
    else:
        a = sum(dm) >= 2
        b = res["P2_MAE"]["M0 FACTOR"][0] is not None and res["P2_MAE"]["M0 FACTOR"][0] < res["P2_MAE"]["BLIND"][0]
        dec["P2"] = "SUPPORTED" if (a and b) else ("REFUTED" if not a else "INCONCLUSIVE")
    p1o = [r for r in res["P1"] if "obs" in r]
    if p1o:
        dec["P3"] = dict(M0_coverage=float(np.mean([r["M0_inside"] for r in p1o])), M1_coverage=float(np.mean([r["M1_inside"] for r in p1o])),
                         M0_IS90=float(np.mean([r["M0_IS90"] for r in p1o])), M1_IS90=float(np.mean([r["M1_IS90"] for r in p1o])))
    res["decisions"] = dec
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "score3.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    print(json.dumps(dict(P1_MAE=res["P1_MAE"], P2_MAE=res["P2_MAE"], decisions=dec), indent=1, default=float))


if __name__ == "__main__":
    main()
