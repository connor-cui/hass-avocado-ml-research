"""Hardest baseline (protocol_hardest_baseline.json; hashed before running): mechanism-derived temperature factor vs an
Arrhenius rule whose Ea is FITTED on the project's own training harvest (Xavier 2024, 10 vs 20 C). Scored on the locked
blind-holdout extraction. AI-written (Claude).   python hardest_baseline.py -> results/hardest_baseline.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "hass_thermal_time"))
import score_holdout_v2 as S  # noqa: E402

R = 8.314
LN2 = math.log(2.0)


def ea_from_ratio(r10_20):
    """Ea (J/mol) such that ratio(10 C, ref 20 C) = r10_20 under exp((Ea/R)(1/T - 1/Tref))."""
    return R * math.log(r10_20) / (1 / 283.15 - 1 / 293.15)


def ratio(Ea, T, Tref):
    return math.exp(Ea / R * (1 / (T + 273.15) - 1 / (Tref + 273.15)))


def xavier_ratios():
    import run as RT                                        # model/hass_thermal_time/run.py (reads only the Xavier data)
    df = RT.fruit_table()
    out = {}
    for ev in ("T3", "T5"):
        med = {}
        for g in ("T10", "T20"):
            d = df[df.group == g]
            med[g] = RT.km_median(d[ev].fillna(d.last_t).to_numpy(float), d[f"{ev}_censored"].to_numpy(bool))
        out[ev] = dict(median_T10=med["T10"], median_T20=med["T20"], ratio=med["T10"] / med["T20"])
    out["SLOPE"] = dict(ratio=4.390 / 2.116, note="dataset paper's days-per-stage slopes (known before)")
    return out


def errors(ext_ds, temps, rule):
    Tref = float(ext_ds["reference_T_C"])
    d_ref = S.obs_days(ext_ds["days_to_ripe"][f"{Tref:g}"], ext_ds.get("_which", "mean"))
    rows = []
    for T in temps:
        d = S.obs_days(ext_ds["days_to_ripe"][f"{T:g}"], ext_ds.get("_which", "mean"))
        if d is None or d_ref is None:
            continue
        ro = d / d_ref
        rows.append(dict(T_C=T, observed=ro, pred=rule(T, Tref), err=abs(math.log(ro / rule(T, Tref)))))
    return rows


def main():
    ext = json.loads((HERE / "extracted.json").read_text(encoding="utf-8"))
    xr = xavier_ratios()
    rules = {"FIT-T3": ea_from_ratio(xr["T3"]["ratio"]), "FIT-T5": ea_from_ratio(xr["T5"]["ratio"]),
             "FIT-SLOPE": ea_from_ratio(xr["SLOPE"]["ratio"])}
    grids = {ds: S.load_grid(ds) for ds in ("D1", "D2")}

    def factor(ds, key="firmness_below_15N_day"):
        return lambda T, Tref: S.predict(grids[ds], T, Tref, key)[0]
    fn = {name: (lambda Ea: (lambda T, Tref: ratio(Ea, T, Tref)))(Ea) for name, Ea in rules.items()}
    fn["Q10=2"] = lambda T, Tref: math.exp((Tref - T) / 10 * LN2)
    fn["BLIND"] = lambda T, Tref: 1.0
    res = dict(protocol="protocol_hardest_baseline.json", xavier=xr,
               fitted_Ea_J_mol=rules, implied_ratio_10_20={k: ratio(v, 10.0, 20.0) for k, v in rules.items()},
               factor_ratio_10_20_central=float(grids["D1"]["central_c0.0"][list(grids["D1"]["temps"]).index(10.0), 2]
                                                / grids["D1"]["central_c0.0"][list(grids["D1"]["temps"]).index(20.0), 2]),
               comparisons={})
    Tref1 = float(ext["D1"]["reference_T_C"])
    allT1 = sorted(float(t) for t in ext["D1"]["days_to_ripe"] if float(t) != Tref1)
    sets = {"D1_primary": ("D1", [t for t in allT1 if 10 <= t <= 25]), "D1_extended": ("D1", [t for t in allT1 if 5 <= t < 30]),
            "D2": ("D2", sorted(float(t) for t in ext["D2"]["days_to_ripe"] if float(t) != float(ext["D2"]["reference_T_C"])))}
    for which in ("mean", "A", "B"):
        for sname, (ds, temps) in sets.items():
            e = dict(ext[ds], _which=which)
            table = {"FACTOR": errors(e, temps, factor(ds)), "FACTOR_halffirm": errors(e, temps, factor(ds, "firmness_half_day"))}
            for k, f in fn.items():
                table[k] = errors(e, temps, f)
            summ = {k: dict(mean_err=float(np.mean([r["err"] for r in v])), per_T={r["T_C"]: round(r["err"], 4) for r in v},
                            pred={r["T_C"]: round(r["pred"], 4) for r in v}) for k, v in table.items()}
            cmp = {}
            for base in ("FIT-T3", "FIT-T5", "FIT-SLOPE", "Q10=2", "BLIND"):
                fe, be = table["FACTOR"], table[base]
                wins = sum(a["err"] < b["err"] for a, b in zip(fe, be))
                n = len(fe)
                need = math.ceil(0.75 * n)
                mf, mb = summ["FACTOR"]["mean_err"], summ[base]["mean_err"]
                verdict = ("FACTOR BETTER" if (mf < mb and wins >= need) else
                           f"{base} BETTER" if (mb < mf and (n - wins) >= need) else "NO CLEAR DIFFERENCE")
                cmp[base] = dict(factor_mean=mf, base_mean=mb, factor_wins=wins, n=n, verdict=verdict)
            res["comparisons"][f"{sname}|{which}"] = dict(errors=summ, factor_vs=cmp)
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "hardest_baseline.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("Xavier ratios:", {k: round(v["ratio"], 3) for k, v in xr.items()}, "| implied Ea kJ/mol:",
          {k: round(v / 1000, 1) for k, v in rules.items()}, "| factor 10/20:", round(res["factor_ratio_10_20_central"], 3))
    for key, v in res["comparisons"].items():
        if key.endswith("|mean"):
            print(key, {b: (round(c["factor_mean"], 3), round(c["base_mean"], 3), f'{c["factor_wins"]}/{c["n"]}', c["verdict"])
                        for b, c in v["factor_vs"].items()})


if __name__ == "__main__":
    main()
