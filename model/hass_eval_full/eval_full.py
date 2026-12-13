"""Full diagnostic evaluation of the current Hass model (frozen M0 temperature/storage mechanism) on the open Hass
ripening database. AI-written (Claude), 13 Dec 2026.

POST HOC AND DESCRIPTIVE. Every row here was already scored once (database test 07004f1). Nothing here is a test;
it is a diagnosis to find what goes wrong. The sealed storage sets (Dixon 2008, Vazquez-Lopez 2022) and the blind
holdouts are NOT read here.

Unit: block-centred log days (same as the database test). S blocks = same lot/endpoint/ripening T, >=2 storage
conditions. Models: M0 (frozen central, chamber 0.0; draws pooled over both chamber assumptions), BLIND, Q10-2,
FIT-LOSO (2-feature rule refitted without the row's source), E-AGE-IN (kappa 0.35, fitted on these same rows:
in-sample), E-AGE-LOSO (kappa refitted without the row's source).
  python eval_full.py -> results/eval_full.json, results/rows.csv, results/summary.md
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "model" / "hass_database_test"))
import score_database as S  # noqa: E402

OUT = HERE / "results"
RNG_SEED, NBOOT = 20261213, 4000
MODELS = ("M0", "BLIND", "Q10-2", "FIT-LOSO", "E-AGE-IN", "E-AGE-LOSO")


# ------------------------------------------------------------------------------------------------ data
def load():
    zf = np.load(S.HERE / "frozen_database.npz", allow_pickle=False)
    z = {k: zf[k] for k in zf.files}          # NpzFile re-reads from the zip on every access; load once
    idx = {k: i for i, k in enumerate(z["keys"].tolist())}
    rows, excl = S.load_rows(str(ROOT / "data/hass_ripening_db/merged/ripening_times_analysis.csv"), str(S.HERE / "lot_assignment.csv"))
    lots = {int(r["row_uid"]): r for r in csv.DictReader(open(S.HERE / "lot_assignment.csv", encoding="utf-8"))}
    src = {r["source_id"]: r for r in csv.DictReader(open(ROOT / "data/hass_ripening_db/sources.csv", encoding="utf-8"))}
    for r in rows:
        lab = lots[r["uid"]]["group_label"] + " " + lots[r["uid"]]["treatment"]
        r["label"] = lab
        m = re.search(r"(\d{2}(?:\.\d+)?)\s*%\s*(?:DW|DM|dry)", lab, re.I) or re.search(r"DM\s*[>=<]*\s*(\d{2}(?:\.\d+)?)\s*%", lab, re.I)
        r["dm"] = float(m.group(1)) if m else None
        low = lab.lower()
        r["season"] = ("early" if re.search(r"early|temprana|\bh1\b", low) else
                       "late" if re.search(r"late|tard[ií]a|\bh3\b", low) else
                       "mid" if re.search(r"middle|mid-|mid |media|\bh2\b", low) else None)
        s = src.get(r["source"], {})
        r["country"] = (s.get("country") or "?").strip() or "?"
        yr = re.search(r"(19|20)\d\d", r["source"])
        r["year"] = int(yr.group(0)) if yr else None
    rows = S.collapse(rows)
    return z, idx, rows, excl


def m0(z, idx, r, ch="0.0"):
    return float(z[f"central_c{ch}"][idx[S.ckey(r["sT"], r["sd"], r["rT"])]])


def m0_draws(z, idx, r):
    i = idx[S.ckey(r["sT"], r["sd"], r["rT"])]
    return np.concatenate([z["draws_c0.0"][i], z["draws_c0.1"][i]])


def eage(z, idx, r, k):
    base = float(z["central_c0.0"][idx[S.ckey(None, 0, r["rT"])]])
    d20 = float(z["central_c0.0"][idx["none_0_20"]])
    if r["sT"] is None:
        return math.log(max(base, S.FLOOR))
    return math.log(max(base * max(1 - k * r["sd"] * 2 ** ((r["sT"] - 20) / 10) / d20, 0.0), S.FLOOR))


def fit_kappa(blocks_, z, idx, exclude):
    grid = np.round(np.arange(0, 3.001, 0.01), 2)
    best, bl = None, 1e9
    for k in grid:
        e = defaultdict(list)
        for b in blocks_:
            if b[0]["source"] == exclude:
                continue
            p = np.array([eage(z, idx, r, k) for r in b]); y = np.array([r["y"] for r in b])
            e[b[0]["source"]].append(np.mean(np.abs((y - y.mean()) - (p - p.mean()))))
        loss = np.mean([np.mean(v) for v in e.values()])
        if loss < bl:
            best, bl = float(k), loss
    return best


# ------------------------------------------------------------------------------------------------ predictions
def build(z, idx, rows, kind):
    bl = S.blocks(rows, kind)
    sources = sorted({b[0]["source"] for b in bl})
    k_loso = {s: fit_kappa(bl, z, idx, s) for s in sources} if kind == "S" else {}
    fit_coef = {s: S.fit_loso(bl, s) for s in sources}
    out, undefined = [], []
    for bi, b in enumerate(bl):
        src = b[0]["source"]
        y = np.array([r["y"] for r in b])
        p = {}
        mm = np.array([m0(z, idx, r) for r in b])
        if not np.isfinite(mm).all():
            undefined.append(dict(source=src, lot=b[0]["lot"], conditions=[S.ckey(r["sT"], r["sd"], r["rT"]) for r in b],
                                  m0=[None if not np.isfinite(v) else v for v in mm]))
            continue
        p["M0"] = np.log(np.maximum(mm, S.FLOOR))
        p["BLIND"] = np.zeros(len(b))
        p["Q10-2"] = np.array([-math.log(2) * (r["rT"] - 20) / 10 for r in b])
        p["FIT-LOSO"] = np.array([S.features(r) @ fit_coef[src] for r in b])
        if kind == "S":
            p["E-AGE-IN"] = np.array([eage(z, idx, r, 0.35) for r in b])
            p["E-AGE-LOSO"] = np.array([eage(z, idx, r, k_loso[src]) for r in b])
        D = np.array([np.log(np.maximum(m0_draws(z, idx, r), S.FLOOR)) for r in b])     # rows x 800
        ok = np.isfinite(D).all(0)
        Dc = D[:, ok] - D[:, ok].mean(0)
        ref = int(np.argmin([(0 if r["sT"] is None else r["sd"] * 2 ** ((r["sT"] - 20) / 10)) for r in b]))
        for j, r in enumerate(b):
            rec = dict(block=bi, source=src, lot=r["lot"], fam=r["fam"], sT=r["sT"], sd=r["sd"], rT=r["rT"], seen=r["seen"],
                       dm=r["dm"], season=r["season"], country=r["country"], year=r["year"], n_rows=r["n_rows"],
                       yc=float(y[j] - y.mean()), y=float(y[j]), is_ref=j == ref,
                       dose=0.0 if r["sT"] is None else r["sd"] * 2 ** ((r["sT"] - 20) / 10),
                       obs_contrast=float(y[j] - y[ref]), share_draws_undefined=float(1 - ok.mean()),
                       share_draws_at_floor=float(np.mean(D[j, ok] <= math.log(S.FLOOR) + 1e-9)))
            for k, v in p.items():
                rec[f"pc_{k}"] = float(v[j] - v.mean())
                rec[f"contrast_{k}"] = float(v[j] - v[ref])
            rec["m0_abs_logdays"] = float(p["M0"][j])
            if ok.sum() >= 50:
                d = Dc[j]
                rec["pit"] = float(np.mean(d < rec["yc"]) + 0.5 * np.mean(d == rec["yc"]))
                rec["q"] = {str(a): float(np.quantile(d, a)) for a in (0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95)}
                # sample CRPS: E|X-y| - 0.5 E|X-X'|
                xs = np.sort(d)
                n = len(xs)
                e1 = np.mean(np.abs(xs - rec["yc"]))
                e2 = np.sum((2 * np.arange(1, n + 1) - n - 1) * xs) / (n * n)
                rec["crps_M0"] = float(e1 - e2)
            out.append(rec)
    return out, undefined, k_loso


# ------------------------------------------------------------------------------------------------ metrics
def boot_ci(vals_by_source, fn=np.mean):
    keys = sorted(vals_by_source)
    rng = np.random.default_rng(RNG_SEED)
    stats_ = []
    for _ in range(NBOOT):
        pick = rng.choice(keys, len(keys))
        stats_.append(fn(np.concatenate([vals_by_source[k] for k in pick])))
    return [float(np.quantile(stats_, 0.025)), float(np.quantile(stats_, 0.975))]


def point_metrics(R, k):
    e = np.array([r["yc"] - r[f"pc_{k}"] for r in R])
    by_src = defaultdict(list)
    for r, ee in zip(R, e):
        by_src[r["source"]].append(abs(ee))
    sw = float(np.mean([np.mean(v) for v in by_src.values()]))
    return dict(n=len(e), mae=float(np.mean(np.abs(e))), rmse=float(np.sqrt(np.mean(e ** 2))),
                median_ae=float(np.median(np.abs(e))), bias=float(np.mean(e)), max_ae=float(np.max(np.abs(e))),
                within_10pct=float(np.mean(np.abs(e) <= math.log(1.1))), within_25pct=float(np.mean(np.abs(e) <= math.log(1.25))),
                source_weighted_mae=sw, n_sources=len(by_src))


def contrast_metrics(R, k):
    """Non-reference rows: observed vs predicted contrast to the block's least-stored condition."""
    C = [r for r in R if not r["is_ref"]]
    o = np.array([r["obs_contrast"] for r in C]); p = np.array([r[f"contrast_{k}"] for r in C])
    out = dict(n=len(C))
    if len(C) < 3:
        return out
    if np.std(p) > 1e-9:
        slope = float(np.sum(o * p) / np.sum(p * p))                   # through origin: o = s * p
        by = defaultdict(list)
        for r, oo, pp in zip(C, o, p):
            by[r["source"]].append((oo, pp))
        keys = sorted(by); rng = np.random.default_rng(RNG_SEED); bs = []
        for _ in range(NBOOT):
            pick = rng.choice(keys, len(keys)); arr = np.array([t for kk in pick for t in by[kk]])
            if np.sum(arr[:, 1] ** 2) > 1e-12:
                bs.append(np.sum(arr[:, 0] * arr[:, 1]) / np.sum(arr[:, 1] ** 2))
        out.update(slope_through_origin=slope, slope_ci95=[float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))],
                   pearson=float(stats.pearsonr(o, p)[0]), spearman=float(stats.spearmanr(o, p)[0]))
    out.update(sign_agreement=float(np.mean(np.sign(o) == np.sign(p))), obs_mean_contrast=float(o.mean()),
               pred_mean_contrast=float(p.mean()), sd_ratio_obs_over_pred=float(np.std(o) / np.std(p)) if np.std(p) > 1e-9 else None,
               share_obs_shorter_than_ref=float(np.mean(o < 0)), share_pred_shorter_than_ref=float(np.mean(p < 0)))
    return out


def ordering_metrics(R, k):
    rhos, conc, disc, ties = [], 0, 0, 0
    for b in {r["block"] for r in R}:
        B = [r for r in R if r["block"] == b]
        if len(B) < 2:
            continue
        o = np.array([r["yc"] for r in B]); p = np.array([r[f"pc_{k}"] for r in B])
        for i in range(len(B)):
            for j in range(i + 1, len(B)):
                s = np.sign(o[i] - o[j]) * np.sign(p[i] - p[j])
                conc += s > 0; disc += s < 0; ties += s == 0
        if len(B) >= 3 and np.std(p) > 1e-9 and np.std(o) > 1e-9:
            rhos.append(stats.spearmanr(o, p)[0])
    tot = conc + disc + ties
    return dict(pairs=int(tot), concordant=float(conc / tot) if tot else None, discordant=float(disc / tot) if tot else None,
                tied_pred_or_obs=float(ties / tot) if tot else None, mean_within_block_spearman=float(np.mean(rhos)) if rhos else None,
                n_blocks_spearman=len(rhos))


def interval_metrics(R):
    P = [r for r in R if "pit" in r]
    pit = np.array([r["pit"] for r in P])
    out = dict(n=len(P))
    for lo, hi, nm in ((0.25, 0.75, "50"), (0.1, 0.9, "80"), (0.05, 0.95, "90")):
        inside = np.array([r["q"][str(lo)] <= r["yc"] <= r["q"][str(hi)] for r in P])
        width = np.array([r["q"][str(hi)] - r["q"][str(lo)] for r in P])
        out[f"coverage_{nm}"] = float(inside.mean()); out[f"mean_width_{nm}"] = float(width.mean())
    a = 0.1
    isc = [(r["q"]["0.95"] - r["q"]["0.05"]) + 2 / a * max(r["q"]["0.05"] - r["yc"], 0) + 2 / a * max(r["yc"] - r["q"]["0.95"], 0) for r in P]
    out["interval_score_90"] = float(np.mean(isc))
    out["crps_mean"] = float(np.mean([r["crps_M0"] for r in P]))
    out["pit_hist_10"] = np.histogram(pit, bins=10, range=(0, 1))[0].tolist()
    out["pit_extreme_share"] = float(np.mean((pit < 0.05) | (pit > 0.95)))
    out["pit_ks_p"] = float(stats.kstest(pit, "uniform").pvalue)
    out["pit_mean"] = float(pit.mean())
    return out


def subgroup(R, key_fn, models=("M0", "BLIND", "FIT-LOSO", "E-AGE-LOSO")):
    g = defaultdict(list)
    for r in R:
        k = key_fn(r)
        if k is not None:
            g[k].append(r)
    out = {}
    for k, v in sorted(g.items(), key=lambda t: str(t[0])):
        d = dict(n=len(v), n_sources=len({r["source"] for r in v}), n_blocks=len({r["block"] for r in v}))
        for m in models:
            if f"pc_{m}" in v[0]:
                e = np.array([r["yc"] - r[f"pc_{m}"] for r in v])
                d[m] = dict(mae=float(np.mean(np.abs(e))), bias=float(np.mean(e)))
        nr = [r for r in v if not r["is_ref"]]
        if nr:
            d["mean_obs_contrast"] = float(np.mean([r["obs_contrast"] for r in nr]))
            d["mean_M0_contrast"] = float(np.mean([r["contrast_M0"] for r in nr]))
        out[str(k)] = d
    return out


def variance_components(R, k):
    """One-way method-of-moments: residual e = yc - pc split into between-source and within-source variance."""
    g = defaultdict(list)
    for r in R:
        if not r["is_ref"]:
            g[r["source"]].append(r["obs_contrast"] - r[f"contrast_{k}"])
    groups = [np.array(v) for v in g.values() if len(v) >= 1]
    N = sum(len(x) for x in groups); a = len(groups)
    grand = np.concatenate(groups).mean()
    ssb = sum(len(x) * (x.mean() - grand) ** 2 for x in groups); ssw = sum(((x - x.mean()) ** 2).sum() for x in groups)
    msb = ssb / (a - 1); msw = ssw / (N - a)
    n0 = (N - sum(len(x) ** 2 for x in groups) / N) / (a - 1)
    tau2 = max((msb - msw) / n0, 0.0)
    return dict(n=N, n_sources=a, between_source_var=float(tau2), within_source_var=float(msw),
                icc=float(tau2 / (tau2 + msw)) if tau2 + msw > 0 else None, mean_residual_contrast=float(grand))


def dose_slopes(R):
    """Per source: OLS slope of observed contrast and M0 contrast on storage thermal dose (days-at-20C equivalent)."""
    g = defaultdict(list)
    for r in R:
        g[r["source"]].append(r)
    out = {}
    for s, v in g.items():
        x = np.array([r["dose"] for r in v]); bl = np.array([r["block"] for r in v])
        if np.ptp(x) < 1e-9:
            continue
        # demean within block
        xc = x.copy(); yo = np.array([r["yc"] for r in v]); ym = np.array([r["pc_M0"] for r in v])
        for b in set(bl):
            m = bl == b; xc[m] = x[m] - x[m].mean()
        if np.sum(xc ** 2) < 1e-9:
            continue
        out[s] = dict(n=len(v), obs_slope_per_dose_day=float(np.sum(xc * yo) / np.sum(xc ** 2)),
                      m0_slope_per_dose_day=float(np.sum(xc * ym) / np.sum(xc ** 2)),
                      dose_range=[float(x.min()), float(x.max())])
    return out


def influence(R):
    out = {}
    srcs = sorted({r["source"] for r in R})
    def swm(RR, k):
        g = defaultdict(list)
        for r in RR:
            g[r["source"]].append(abs(r["yc"] - r[f"pc_{k}"]))
        return np.mean([np.mean(v) for v in g.values()])
    base = swm(R, "M0") - swm(R, "BLIND")
    for s in srcs:
        RR = [r for r in R if r["source"] != s]
        out[s] = dict(m0_minus_blind_without=float(swm(RR, "M0") - swm(RR, "BLIND")),
                      m0_minus_fit_without=float(swm(RR, "M0") - swm(RR, "FIT-LOSO")))
    return dict(full_m0_minus_blind=float(base), leave_one_source_out=out)


def level_metrics(R):
    """Absolute level for the block reference rows: observed log days minus M0 log days, by endpoint family."""
    g = defaultdict(list)
    for r in R:
        if r["is_ref"]:
            g[r["fam"]].append(r["y"] - r["m0_abs_logdays"])
    return {k: dict(n=len(v), mean_log_obs_minus_m0=float(np.mean(v)), sd=float(np.std(v)),
                    implied_ratio=float(math.exp(np.mean(v)))) for k, v in g.items()}


# ------------------------------------------------------------------------------------------------ main
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    z, idx, rows, excl = load()
    res = dict(label="POST HOC descriptive diagnosis; all rows already scored once (database test 07004f1); not a test.",
               excluded=excl, n_condition_rows=len(rows))
    R, undef, kl = build(z, idx, rows, "S")
    res["S"] = dict(n_rows=len(R), n_blocks=len({r["block"] for r in R}), n_sources=len({r["source"] for r in R}),
                    blocks_model_undefined=undef, kappa_loso=kl)
    sm = res["S"]
    sm["point"] = {m: point_metrics(R, m) for m in MODELS}
    sm["contrast"] = {m: contrast_metrics(R, m) for m in MODELS}
    sm["ordering"] = {m: ordering_metrics(R, m) for m in MODELS}
    sm["interval_M0"] = interval_metrics(R)
    sm["variance_components"] = {m: variance_components(R, m) for m in ("M0", "BLIND", "FIT-LOSO", "E-AGE-LOSO")}
    band_T = lambda r: None if r["sT"] is None else ("a: <=2.5C" if r["sT"] <= 2.5 else "b: 3-5C" if r["sT"] <= 5 else "c: 5.5-7.5C" if r["sT"] <= 7.5 else "d: 8-12C" if r["sT"] <= 12 else "e: >12C")
    band_d = lambda r: None if r["sT"] is None else ("a: <=7d" if r["sd"] <= 7 else "b: 8-14d" if r["sd"] <= 14 else "c: 15-21d" if r["sd"] <= 21 else "d: 22-30d" if r["sd"] <= 30 else "e: >30d")
    band_dose = lambda r: ("0 unstored" if r["dose"] == 0 else "a: <2" if r["dose"] < 2 else "b: 2-4" if r["dose"] < 4 else "c: 4-8" if r["dose"] < 8 else "d: >=8")
    sm["by_storage_T"] = subgroup(R, band_T)
    sm["by_storage_days"] = subgroup(R, band_d)
    sm["by_thermal_dose"] = subgroup(R, band_dose)
    sm["by_T_x_days"] = subgroup(R, lambda r: None if r["sT"] is None else f"{band_T(r)[:1]}{band_d(r)[:1]}")
    sm["by_ripening_T"] = subgroup(R, lambda r: f"{r['rT']:g}C")
    sm["by_endpoint"] = subgroup(R, lambda r: r["fam"])
    sm["by_seen_status"] = subgroup(R, lambda r: r["seen"])
    sm["by_country"] = subgroup(R, lambda r: r["country"])
    sm["by_decade"] = subgroup(R, lambda r: None if r["year"] is None else f"{r['year'] // 10 * 10}s")
    sm["by_dm_band"] = subgroup(R, lambda r: None if r["dm"] is None else ("a: <25%" if r["dm"] < 25 else "b: 25-30%" if r["dm"] < 30 else "c: >=30%"))
    sm["by_season"] = subgroup(R, lambda r: r["season"])
    sm["by_source"] = subgroup(R, lambda r: r["source"])
    sm["by_m0_draws_at_floor"] = subgroup(R, lambda r: "some draws ripe in storage" if r["share_draws_at_floor"] > 0 else "none")
    sm["dose_slopes_by_source"] = dose_slopes(R)
    ds = sm["dose_slopes_by_source"]
    if ds:
        ob = np.array([v["obs_slope_per_dose_day"] for v in ds.values()]); mo = np.array([v["m0_slope_per_dose_day"] for v in ds.values()])
        sm["dose_slope_summary"] = dict(n_sources=len(ds), median_obs=float(np.median(ob)), median_m0=float(np.median(mo)),
                                        sources_obs_steeper_negative=int(np.sum(ob < mo)),
                                        sources_m0_positive_slope=int(np.sum(mo > 0)), sources_obs_positive_slope=int(np.sum(ob > 0)))
    sm["influence"] = influence(R)
    sm["level_reference_rows"] = level_metrics(R)
    worst = sorted(R, key=lambda r: -abs(r["yc"] - r["pc_M0"]))[:20]
    sm["worst_rows_M0"] = [dict(source=r["source"], lot=r["lot"], cond=S.ckey(r["sT"], r["sd"], r["rT"]), fam=r["fam"],
                                obs_contrast=round(r["obs_contrast"], 3), m0_contrast=round(r["contrast_M0"], 3),
                                resid=round(r["yc"] - r["pc_M0"], 3)) for r in worst]
    # E-AGE vs M0 per storage band: does the fixed form help where M0 fails?
    # T side (database): only Donadon met the rules; reported for completeness
    RT, undefT, _ = build(z, idx, rows, "T")
    res["T"] = dict(n_rows=len(RT), n_blocks=len({r["block"] for r in RT}), sources=sorted({r["source"] for r in RT}),
                    point={m: point_metrics(RT, m) for m in ("M0", "BLIND", "Q10-2")} if RT else {},
                    blocks_model_undefined=undefT)
    (OUT / "eval_full.json").write_text(json.dumps(res, indent=1, default=lambda o: None), encoding="utf-8")
    keys = [k for k in R[0] if k not in ("q",)]
    with open(OUT / "rows.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore"); w.writeheader(); w.writerows(R)
    print(json.dumps({k: sm[k] for k in ("point", "contrast", "interval_M0", "variance_components", "dose_slope_summary")}, indent=1))


if __name__ == "__main__":
    main()
