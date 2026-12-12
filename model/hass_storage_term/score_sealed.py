"""Score the sealed-group test (protocol_storage_term.json). AI-written (Claude), written and hashed BEFORE any sealed
value was extracted. Reads the adjudicated extraction CSV and the frozen predictions; nothing is refitted.
  python score_sealed.py --extracted extracted_sealed.csv --out results/score_sealed.json
CSV columns: source_id, lot_id, endpoint_family, storage_T_C, storage_days, ripening_T_C, value_days, censored (yes/no),
air_yes_no, rh_pct, drop_m, note
"""
import argparse, csv, hashlib, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
FLOOR, N_BOOT, SEED = 0.5, 10_000, 20261212
FAMILIES = {"eating_ripe", "climacteric_peak", "shelf_life"}


def key(sT, sd, rT):
    return f"none_0_{rT:g}" if sT is None else f"{sT:g}_{sd:g}_{rT:g}"


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load(path, fz, fitall):
    rows, excl = [], defaultdict(int)
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["endpoint_family"] not in FAMILIES: excl["family"] += 1; continue
        if r.get("censored", "").strip().lower() == "yes": excl["censored"] += 1; continue
        y, rT, sd = fnum(r["value_days"]), fnum(r["ripening_T_C"]), fnum(r["storage_days"]) or 0.0
        sT = fnum(r["storage_T_C"])
        if y is None or rT is None: excl["no value or ripening T"] += 1; continue
        if sd > 0 and sT is None: excl["storage days without storage T"] += 1; continue
        if sd > 0 and r.get("air_yes_no", "").strip().lower() != "yes": excl["not air storage"] += 1; continue
        if sd == 0: sT = None
        k = key(sT, sd, rT)
        if f"{k}|c0.0" not in fz["M0_central"]: excl["condition not frozen"] += 1; continue
        m0, ea = fz["M0_central"][f"{k}|c0.0"], fz["EAGE_central"][k]
        x = np.array([(rT - 20) / 10, 0.0 if sT is None else sd * 2 ** ((sT - 20) / 10)])
        lg = lambda v: None if v is None else math.log(max(v, FLOOR))
        rows.append(dict(source=r["source_id"], lot=r["lot_id"], fam=r["endpoint_family"], sT=sT, sd=sd, rT=rT,
                         rh=r.get("rh_pct", ""), drop=r.get("drop_m", ""), y=math.log(max(y, FLOOR)),
                         pred={"E-AGE": lg(ea), "M0 FACTOR": lg(m0), "BLIND": 0.0, "FIT-ALL": float(x @ fitall),
                               "Q10-2": -math.log(2) * (rT - 20) / 10}))
    return rows, dict(excl)


def blocks(rows, kind):
    g = defaultdict(list)
    for r in rows:
        k = (r["source"], r["lot"], r["fam"], r["rT"]) if kind == "S" else (r["source"], r["lot"], r["fam"], r["sT"], r["sd"], r["rh"], r["drop"])
        g[k].append(r)
    if kind == "S":
        return [v for v in g.values() if len({(r["sT"], r["sd"]) for r in v}) >= 2]
    return [v for v in g.values() if len({r["rT"] for r in v}) >= 2]


def score(bl, comps):
    recs, dropped = [], 0
    for b in bl:
        ok = [r for r in b if all(r["pred"][c] is not None for c in comps)]
        dropped += len(b) - len(ok)
        if len(ok) < 2: continue
        y = np.array([r["y"] for r in ok]); yc = y - y.mean()
        err = {}
        for c in comps:
            p = np.array([r["pred"][c] for r in ok]); err[c] = float(np.mean(np.abs(yc - (p - p.mean()))))
        recs.append(dict(source=ok[0]["source"], lot=ok[0]["lot"], fam=ok[0]["fam"], n=len(ok),
                         conditions=[key(r["sT"], r["sd"], r["rT"]) for r in ok], err=err))
    return recs, dropped


def compare(recs, a, b):
    if not recs: return dict(n_blocks=0)
    d = np.array([r["err"][a] - r["err"][b] for r in recs])
    rng = np.random.default_rng(SEED)
    boot = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(N_BOOT)])
    lo, hi = np.quantile(boot, [0.025, 0.975])
    verdict = f"{a} BEATS {b}" if hi < 0 else (f"{a} LOSES to {b}" if lo > 0 else "NO DIFFERENCE")
    by_src = defaultdict(list)
    for r, x in zip(recs, d): by_src[r["source"]].append(x)
    return dict(n_blocks=len(recs), n_sources=len(by_src), mean_a=float(np.mean([r["err"][a] for r in recs])),
                mean_b=float(np.mean([r["err"][b] for r in recs])), diff=float(d.mean()), ci95=[float(lo), float(hi)],
                blocks_a_better=int((d < 0).sum()), source_mean_diff={s: float(np.mean(v)) for s, v in by_src.items()}, verdict=verdict)


def band_errors(recs_rows, comps):
    """Secondary: mean |centred residual| of stored rows by storage band."""
    out = defaultdict(lambda: defaultdict(list))
    for b in recs_rows:
        y = np.array([r["y"] for r in b]); yc = y - y.mean()
        for c in comps:
            p = np.array([r["pred"][c] for r in b]); res = np.abs(yc - (p - p.mean()))
            for r, e in zip(b, res):
                if r["sT"] is None: continue
                band = "1-2 C" if r["sT"] <= 2.5 else ("3-5 C" if r["sT"] <= 5.5 else "8 C")
                out[band][c].append(float(e))
    return {bd: {c: dict(mean=float(np.mean(v)), n=len(v)) for c, v in d.items()} for bd, d in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extracted", default=str(HERE / "extracted_sealed.csv"))
    ap.add_argument("--out", default=str(HERE / "results/score_sealed.json"))
    a = ap.parse_args()
    fz = json.loads((HERE / "frozen_sealed.json").read_text(encoding="utf-8"))
    fitall = np.array(json.loads((HERE / "fitall.json").read_text(encoding="utf-8"))["coef"])
    rows, excl = load(a.extracted, fz, fitall)
    res = dict(protocol="protocol_storage_term.json", extracted_sha256=hashlib.sha256(Path(a.extracted).read_bytes()).hexdigest(),
               excluded=excl, n_rows=len(rows))
    S_comps = ["E-AGE", "M0 FACTOR", "BLIND", "FIT-ALL"]
    sb = blocks(rows, "S"); srec, sdrop = score(sb, S_comps)
    res["S"] = dict(blocks=srec, rows_dropped_undefined=sdrop,
                    P1_EAGE_vs_M0=compare(srec, "E-AGE", "M0 FACTOR"), P2_EAGE_vs_BLIND=compare(srec, "E-AGE", "BLIND"),
                    sec_EAGE_vs_FITALL=compare(srec, "E-AGE", "FIT-ALL"), sec_M0_vs_BLIND=compare(srec, "M0 FACTOR", "BLIND"),
                    sec_bands=band_errors([[r for r in b if all(r["pred"][c] is not None for c in S_comps)] for b in sb], S_comps))
    res["S"]["fix_supported"] = bool(res["S"]["P1_EAGE_vs_M0"].get("verdict") == "E-AGE BEATS M0 FACTOR"
                                     and res["S"]["P2_EAGE_vs_BLIND"].get("verdict") == "E-AGE BEATS BLIND")
    T_comps = ["M0 FACTOR", "BLIND", "Q10-2", "FIT-ALL"]
    tb = blocks(rows, "T"); trec, tdrop = score(tb, T_comps)
    res["T_secondary"] = dict(blocks=trec, rows_dropped_undefined=tdrop, M0_vs_BLIND=compare(trec, "M0 FACTOR", "BLIND"),
                              M0_vs_Q10=compare(trec, "M0 FACTOR", "Q10-2"), M0_vs_FITALL=compare(trec, "M0 FACTOR", "FIT-ALL"))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps({k: res["S"][k] for k in ("P1_EAGE_vs_M0", "P2_EAGE_vs_BLIND", "sec_EAGE_vs_FITALL", "fix_supported")}, indent=1))
    print(json.dumps({k: res["T_secondary"][k] for k in ("M0_vs_BLIND", "M0_vs_Q10")}, indent=1))


if __name__ == "__main__":
    main()
