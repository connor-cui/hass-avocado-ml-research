"""Merge the two development digitisation passes (rules: docs/momotaro_dev_digitisation_rules.md; protocol section 5).

AI-written (Claude), 2026-12-10. Points are matched by time (nearest within 0.25 d, one-to-one); tolerance per point
|log(yA + 0.1) - log(yB + 0.1)| <= max(0.05 x the series' log(y + 0.1) range, 0.05); final = mean of the passes on
log(y + 0.1), sd_dig = half the absolute difference (floor 0.01). Unmatched points and points outside tolerance go to
a third pass (disputes file). Before merging, the A1 trace numbering of the two passes is cross-checked: each pass-A
trace is compared with every pass-B trace (median |log difference| over time-matched points).
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from . import ARM
from .data import C_LOG, DEV_META

DEV = ARM / "data" / "development"
MATCH_D = 0.25


def read(pass_dir, sid):
    df = pd.read_csv(pass_dir / f"{sid}.csv", comment="#").sort_values("t_d").reset_index(drop=True)
    return df


def match(ta, tb):
    """One-to-one nearest matching within MATCH_D (greedy by distance)."""
    pairs = sorted((abs(a - b), i, j) for i, a in enumerate(ta) for j, b in enumerate(tb) if abs(a - b) <= MATCH_D)
    ui, uj, out = set(), set(), []
    for _, i, j in pairs:
        if i not in ui and j not in uj:
            ui.add(i); uj.add(j); out.append((i, j))
    return sorted(out), [i for i in range(len(ta)) if i not in ui], [j for j in range(len(tb)) if j not in uj]


def cross_check_a1():
    ids = [s for s in DEV_META if s.startswith("A1")]
    M = np.full((len(ids), len(ids)), np.nan)
    for i, a in enumerate(ids):
        A = read(DEV / "passA", a)
        for j, b in enumerate(ids):
            B = read(DEV / "passB", b)
            pr, _, _ = match(A["t_d"].to_numpy(), B["t_d"].to_numpy())
            if pr:
                za = np.log(A["value_uL_kg_h"].to_numpy()[[p[0] for p in pr]] + C_LOG)
                zb = np.log(B["value_uL_kg_h"].to_numpy()[[p[1] for p in pr]] + C_LOG)
                M[i, j] = float(np.median(np.abs(za - zb)))
    return ids, M


def merge_one(sid, b_sid=None):
    A, B = read(DEV / "passA", sid), read(DEV / "passB", b_sid or sid)
    pr, ua, ub = match(A["t_d"].to_numpy(), B["t_d"].to_numpy())
    za_all = np.log(A["value_uL_kg_h"].to_numpy() + C_LOG)
    zb_all = np.log(B["value_uL_kg_h"].to_numpy() + C_LOG)
    rng_log = max(np.ptp(za_all), np.ptp(zb_all))
    tol = max(0.05 * rng_log, 0.05)
    rows, disputes = [], []
    for i, j in pr:
        za, zb = za_all[i], zb_all[j]
        diff = abs(za - zb)
        z = 0.5 * (za + zb)
        rows.append({"series_id": sid, "t_d": 0.5 * (A["t_d"][i] + B["t_d"][j]), "y_uL_kg_h": np.exp(z) - C_LOG,
                     "sd_dig_log": max(0.5 * diff, 0.01),
                     "flag": "within_tolerance" if diff <= tol else "outside_tolerance_pending_pass3",
                     "occluded": f"{A.get('occluded', pd.Series(['']*len(A)))[i]}|{B.get('occluded', pd.Series(['']*len(B)))[j]}"})
        if diff > tol:
            disputes.append({"series_id": sid, "reason": "outside_tolerance", "t_d_A": A["t_d"][i], "t_d_B": B["t_d"][j]})
    for i in ua:
        disputes.append({"series_id": sid, "reason": "unmatched_in_A", "t_d_A": A["t_d"][i], "t_d_B": np.nan})
    for j in ub:
        disputes.append({"series_id": sid, "reason": "unmatched_in_B", "t_d_A": np.nan, "t_d_B": B["t_d"][j]})
    diffs = np.array([abs(za_all[i] - zb_all[j]) for i, j in pr])
    stats = {"n_A": len(A), "n_B": len(B), "matched": len(pr), "unmatched_A": len(ua), "unmatched_B": len(ub),
             "outside_tol": int(np.sum(diffs > tol)) if len(diffs) else 0, "tol_log": tol,
             "median_diff_pct_range": float(np.median(diffs) / rng_log * 100) if len(diffs) else None,
             "max_diff_pct_range": float(np.max(diffs) / rng_log * 100) if len(diffs) else None,
             "unit_A": str(A["unit_printed"].iloc[0]), "unit_B": str(B["unit_printed"].iloc[0])}
    return pd.DataFrame(rows), disputes, stats


def main(mapping=None):
    mapping = mapping or {}
    out = DEV / "final"
    out.mkdir(parents=True, exist_ok=True)
    all_disp, all_stats = [], {}
    for sid in DEV_META:
        df, disp, st = merge_one(sid, mapping.get(sid))
        df.to_csv(out / f"{sid}.csv", index=False)
        all_disp += disp
        all_stats[sid] = st
    pd.DataFrame(all_disp, columns=["series_id", "reason", "t_d_A", "t_d_B"]).to_csv(out / "disputes.csv", index=False)
    (out / "agreement.json").write_text(json.dumps({"mapping_B_for_A": mapping, "series": all_stats}, indent=1))
    return all_stats, all_disp


if __name__ == "__main__":
    if "--cross" in sys.argv:
        ids, M = cross_check_a1()
        print(pd.DataFrame(M, index=[f"A:{i}" for i in ids], columns=[f"B:{i}" for i in ids]).round(3))
    else:
        st, d = main(json.loads(sys.argv[1]) if len(sys.argv) > 1 else None)
        print(json.dumps(st, indent=1)); print(len(d), "disputes")


def apply_pass3(mapping):
    """Pass 3 resolution (rules addendum 2026-12-10). Pass-3 rows follow disputes.csv row order. Unmatched points
    that pass 3 finds as vertices are added (log mean with the pass that had them); if pass 3 says a pass-A-only and a
    pass-B-only point are the same vertex (pass-3 times within 0.25 d), the three readings are combined by the
    outside-tolerance rule so the vertex is not counted twice. Points pass 3 finds absent are dropped."""
    out = DEV / "final"
    disp = pd.read_csv(out / "disputes.csv")
    p3 = pd.read_csv(DEV / "pass3" / "disputes_pass3.csv", comment="#")
    assert len(disp) == len(p3) and (disp["series_id"].values == p3["series_id"].values).all()
    report = {}
    for sid in disp["series_id"].unique():
        fin = pd.read_csv(out / f"{sid}.csv")
        A, B = read(DEV / "passA", sid), read(DEV / "passB", mapping.get(sid, sid))
        zA, zB = np.log(A["value_uL_kg_h"].to_numpy() + C_LOG), np.log(B["value_uL_kg_h"].to_numpy() + C_LOG)
        tol = max(0.05 * max(np.ptp(zA), np.ptp(zB)), 0.05)
        added, n_drop, n_res = [], 0, 0
        for k in np.flatnonzero(disp["series_id"].values == sid):
            d, q = disp.iloc[k], p3.iloc[k]
            if str(q["vertex_present"]).strip().lower() != "yes":
                n_drop += 1
                continue
            z3, t3 = np.log(float(q["value_uL_kg_h"]) + C_LOG), float(q["t_d"])
            if d["reason"] == "outside_tolerance":
                ia = int(np.argmin(np.abs(A["t_d"].to_numpy() - d["t_d_A"])))
                ib = int(np.argmin(np.abs(B["t_d"].to_numpy() - d["t_d_B"])))
                j = int(np.argmin(np.abs(fin["t_d"].to_numpy() - 0.5 * (d["t_d_A"] + d["t_d_B"]))))
                trio = [zA[ia], zB[ib], z3]
                zc = min(trio[:2], key=lambda z: abs(z - z3))
                fin.loc[j, "y_uL_kg_h"] = np.exp(0.5 * (zc + z3)) - C_LOG
                fin.loc[j, "sd_dig_log"] = max(0.5 * (max(trio) - min(trio)), 0.01)
                fin.loc[j, "flag"] = "pass3_resolved" if abs(zc - z3) <= tol else "pass3_outside_tolerance"
                n_res += 1
            else:
                if d["reason"] == "unmatched_in_A":
                    i = int(np.argmin(np.abs(A["t_d"].to_numpy() - d["t_d_A"]))); zo, to, src = zA[i], A["t_d"][i], "A"
                else:
                    i = int(np.argmin(np.abs(B["t_d"].to_numpy() - d["t_d_B"]))); zo, to, src = zB[i], B["t_d"][i], "B"
                added.append({"t3": t3, "z3": z3, "zo": zo, "to": to, "src": src})
        # combine pass-A-only and pass-B-only readings that pass 3 places at the same vertex
        rows, used = [], set()
        for i, a in enumerate(added):
            if i in used:
                continue
            grp = [a] + [b for j, b in enumerate(added) if j > i and j not in used and b["src"] != a["src"]
                         and abs(b["t3"] - a["t3"]) <= MATCH_D]
            used |= {i} | {j for j, b in enumerate(added) if any(b is g for g in grp[1:])}
            z3 = a["z3"]
            if len(grp) == 1:
                z = 0.5 * (a["zo"] + z3); sd = max(0.5 * abs(a["zo"] - z3), 0.01)
                ok = abs(a["zo"] - z3) <= tol; t = 0.5 * (a["to"] + a["t3"])
            else:
                trio = [g["zo"] for g in grp] + [z3]
                zc = min(trio[:-1], key=lambda zz: abs(zz - z3))
                z = 0.5 * (zc + z3); sd = max(0.5 * (max(trio) - min(trio)), 0.01)
                ok = abs(zc - z3) <= tol; t = a["t3"]
            rows.append({"series_id": sid, "t_d": t, "y_uL_kg_h": np.exp(z) - C_LOG, "sd_dig_log": sd,
                         "flag": ("pass3_added" if ok else "pass3_outside_tolerance") + ("_merged_AB" if len(grp) > 1 else ""),
                         "occluded": ""})
        fin = pd.concat([fin, pd.DataFrame(rows)], ignore_index=True).sort_values("t_d").reset_index(drop=True)
        fin.loc[fin["flag"] == "outside_tolerance_pending_pass3", "flag"] = "pass3_missing"
        fin.to_csv(out / f"{sid}.csv", index=False)
        report[sid] = {"n_final": len(fin), "added": len(rows), "resolved": n_res, "dropped_absent": n_drop,
                       "flags": fin["flag"].value_counts().to_dict(),
                       "min_gap_d": float(np.min(np.diff(fin["t_d"].to_numpy()))) if len(fin) > 1 else None}
    ag = json.loads((out / "agreement.json").read_text())
    ag["pass3"] = report
    (out / "agreement.json").write_text(json.dumps(ag, indent=1))
    return report
