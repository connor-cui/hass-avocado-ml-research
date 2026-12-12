"""Score the database test (protocol_database_test.json). Written and hashed BEFORE scoring. AI-written (Claude).
  python score_database.py [--analysis PATH] [--out results/score_database.json]
Inputs: lot_assignment.csv (value-free design labels), frozen_database.npz, and the outcome values from the
database analysis table (by row_uid). Nothing here is tuned on outcomes; FIT-LOSO is refitted per left-out source.
"""
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FLOOR = 0.5            # days; applied to observations and every predictor before logs
FAMILIES = {"eating_ripe", "climacteric_peak", "shelf_life"}
CH = ("0.0", "0.1")
N_BOOT, BOOT_SEED = 10000, 20261212
COMPETITORS = ("M0 FACTOR", "BLIND", "FIT-LOSO", "Q10-2")


def ckey(sT, sd, rT):
    return f"none_0_{rT:g}" if sT is None else f"{sT:g}_{sd:g}_{rT:g}"


def load_rows(analysis_path, lots_path):
    vals = list(csv.DictReader(open(analysis_path, encoding="utf-8")))
    lots = list(csv.DictReader(open(lots_path, encoding="utf-8")))
    rows, excluded = [], defaultdict(int)
    for r in lots:
        if r["endpoint_family"] not in FAMILIES:
            excluded[f"family:{r['endpoint_family']}"] += 1; continue
        if r["air_storage_yes_no"].strip().lower() != "yes":
            excluded["not air storage"] += 1; continue
        if r["single_constant_storage_yes_no"].strip().lower() != "yes":
            excluded["not single constant storage"] += 1; continue
        if r["lot_id"].endswith("__pooled"):
            excluded["pooled over lots"] += 1; continue
        v = vals[int(r["row_uid"])]
        assert v["source_id"] == r["source_id"], "row_uid mismatch"
        try:
            y = float(v["value"])
        except ValueError:
            excluded["no numeric value"] += 1; continue
        sd = float(r["storage_days"] or 0)
        sT = float(r["storage_T_C"]) if (r["storage_T_C"] and sd > 0) else None
        rows.append(dict(uid=int(r["row_uid"]), source=r["source_id"], seen=r["seen_status"], lot=r["lot_id"],
                         fam=r["endpoint_family"], sT=sT, sd=sd if sT is not None else 0.0, rT=float(r["ripening_T_C"]),
                         y=math.log(max(y, FLOOR))))
    return rows, dict(excluded)


def collapse(rows):
    """Average log outcomes of rows with identical conditions within a lot and endpoint family."""
    g = defaultdict(list)
    for r in rows:
        g[(r["lot"], r["fam"], r["sT"], r["sd"], r["rT"])].append(r)
    out = []
    for k, v in g.items():
        r = dict(v[0]); r["y"] = float(np.mean([x["y"] for x in v])); r["n_rows"] = len(v)
        out.append(r)
    return out


def blocks(rows, kind):
    """T blocks: same lot+family+storage, >=2 ripening temperatures. S blocks: same lot+family+ripening T, >=2 storage conditions."""
    g = defaultdict(list)
    for r in rows:
        k = (r["lot"], r["fam"], r["sT"], r["sd"]) if kind == "T" else (r["lot"], r["fam"], r["rT"])
        g[k].append(r)
    return [v for v in g.values() if len(v) >= 2]


def features(r):
    therm = 0.0 if r["sT"] is None else r["sd"] * 2 ** ((r["sT"] - 20.0) / 10.0)
    return np.array([(r["rT"] - 20.0) / 10.0, therm])


def fit_loso(all_blocks, left_out):
    """Least squares on block-centred data from all OTHER sources: y_c = -b*x1_c - k*x2_c."""
    X, Y = [], []
    for b in all_blocks:
        if b[0]["source"] == left_out:
            continue
        F_ = np.array([features(r) for r in b]); y = np.array([r["y"] for r in b])
        X.append(F_ - F_.mean(0)); Y.append(y - y.mean())
    if not X:
        return np.zeros(2)
    X, Y = np.vstack(X), np.concatenate(Y)
    coef = np.zeros(2)
    cols = [j for j in range(2) if np.abs(X[:, j]).sum() > 1e-12]
    if cols:
        sol, *_ = np.linalg.lstsq(X[:, cols], Y, rcond=None)
        coef[cols] = sol
    return coef


def predictions(b, z, all_blocks):
    idx = {k: i for i, k in enumerate(z["keys"].tolist())}
    out = {}
    m = np.array([z["central_c0.0"][idx[ckey(r["sT"], r["sd"], r["rT"])]] for r in b])
    out["M0 FACTOR"] = np.log(np.maximum(np.where(np.isfinite(m), m, np.nan), FLOOR))
    out["BLIND"] = np.zeros(len(b))
    coef = fit_loso(all_blocks, b[0]["source"])
    out["FIT-LOSO"] = np.array([features(r) @ coef for r in b])
    out["Q10-2"] = np.array([-math.log(2) * (r["rT"] - 20.0) / 10.0 for r in b])
    draws = []
    for ch in CH:
        d = np.array([z[f"draws_c{ch}"][idx[ckey(r["sT"], r["sd"], r["rT"])]] for r in b])  # rows x draws
        draws.append(np.log(np.maximum(d, FLOOR)))
    return out, np.concatenate(draws, axis=1), coef


def score_blocks(bl, z, all_blocks):
    recs = []
    for b in bl:
        y = np.array([r["y"] for r in b]); yc = y - y.mean()
        pr, dr, coef = predictions(b, z, all_blocks)
        rec = dict(source=b[0]["source"], seen=b[0]["seen"], lot=b[0]["lot"], fam=b[0]["fam"], n=len(b),
                   conditions=[ckey(r["sT"], r["sd"], r["rT"]) for r in b], fit_coef=coef.tolist(), err={}, signed_M0=None)
        for k, p in pr.items():
            if np.isfinite(p).all():
                rec["err"][k] = float(np.mean(np.abs(yc - (p - p.mean()))))
            else:
                rec["err"][k] = None
        if rec["err"]["M0 FACTOR"] is not None:
            p = pr["M0 FACTOR"]; rec["signed_M0"] = float(np.mean((yc - (p - p.mean())) * np.sign(p - p.mean())))
        ok = np.isfinite(dr).all(axis=0)
        if ok.sum() >= 20:
            dc = dr[:, ok] - dr[:, ok].mean(0)
            lo, hi = np.quantile(dc, 0.05, axis=1), np.quantile(dc, 0.95, axis=1)
            rec["inside90"] = [bool(a <= v <= c) for a, v, c in zip(lo, yc, hi)]
        rec["share_draws_undefined"] = float(1 - ok.mean())
        recs.append(rec)
    return recs


def by_source(recs, k):
    s = defaultdict(list)
    for r in recs:
        if r["err"].get(k) is not None and r["err"].get("M0 FACTOR") is not None:
            s[r["source"]].append(r["err"][k])
    return {src: float(np.mean(v)) for src, v in s.items()}


def compare(recs, a, b):
    sa, sb = by_source(recs, a), by_source(recs, b)
    srcs = sorted(set(sa) & set(sb))
    if not srcs:
        return dict(n_sources=0)
    d = np.array([sa[s] - sb[s] for s in srcs])
    rng = np.random.default_rng(BOOT_SEED)
    boot = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(N_BOOT)])
    lo, hi = np.quantile(boot, [0.025, 0.975])
    verdict = f"{a} BEATS {b}" if hi < 0 else (f"{a} LOSES to {b}" if lo > 0 else "NO DIFFERENCE")
    return dict(n_sources=len(srcs), n_blocks=sum(1 for r in recs if r["source"] in srcs), mean_a=float(np.mean([sa[s] for s in srcs])),
                mean_b=float(np.mean([sb[s] for s in srcs])), diff=float(d.mean()), ci95=[float(lo), float(hi)],
                sources_a_better=int((d < 0).sum()), verdict=verdict)


def summary(recs):
    out = {k: (lambda s: dict(mean=float(np.mean(list(s.values()))) if s else None, n_sources=len(s)))(by_source(recs, k)) for k in COMPETITORS}
    cov = [v for r in recs for v in r.get("inside90", [])]
    out["M0_inside90"] = dict(share=float(np.mean(cov)) if cov else None, n=len(cov))
    sg = [r["signed_M0"] for r in recs if r["signed_M0"] is not None]
    out["M0_signed_mean"] = float(np.mean(sg)) if sg else None
    out["blocks_total"] = len(recs)
    out["blocks_model_undefined"] = sum(1 for r in recs if r["err"].get("M0 FACTOR") is None)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--analysis", default=str(ROOT / "data/hass_ripening_db/merged/ripening_times_analysis.csv"))
    ap.add_argument("--out", default=str(HERE / "results/score_database.json"))
    ap.add_argument("--lots", default=str(HERE / "lot_assignment.csv"))
    ap.add_argument("--frozen", default=str(HERE / "frozen_database.npz"))
    a = ap.parse_args()
    z = np.load(a.frozen, allow_pickle=False)
    rows, excl = load_rows(a.analysis, a.lots)
    rows = collapse(rows)
    res = dict(protocol="protocol_database_test.json", analysis_csv=a.analysis,
               analysis_sha256=hashlib.sha256(Path(a.analysis).read_bytes()).hexdigest(), excluded=excl, n_condition_rows=len(rows))
    for kind in ("T", "S"):
        bl = blocks(rows, kind)
        allb = bl
        recs = score_blocks(bl, z, allb)
        res[kind] = dict(blocks=recs, summary=summary(recs),
                         H_vs_BLIND=compare(recs, "M0 FACTOR", "BLIND"), H_vs_FIT=compare(recs, "M0 FACTOR", "FIT-LOSO"),
                         FIT_vs_BLIND=compare(recs, "FIT-LOSO", "BLIND"))
        if kind == "T":
            res[kind]["M0_vs_Q10"] = compare(recs, "M0 FACTOR", "Q10-2")
        unseen = [r for r in recs if r["seen"] == "unseen"]
        res[kind]["unseen_only"] = dict(summary=summary(unseen), H_vs_BLIND=compare(unseen, "M0 FACTOR", "BLIND"),
                                        H_vs_FIT=compare(unseen, "M0 FACTOR", "FIT-LOSO"))
        er = [r for r in recs if r["fam"] == "eating_ripe"]
        res[kind]["eating_ripe_only"] = dict(H_vs_BLIND=compare(er, "M0 FACTOR", "BLIND"), H_vs_FIT=compare(er, "M0 FACTOR", "FIT-LOSO"))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    for kind in ("T", "S"):
        print(kind, json.dumps({k: res[kind][k] for k in ("summary", "H_vs_BLIND", "H_vs_FIT", "FIT_vs_BLIND")}, indent=1))


if __name__ == "__main__":
    main()
