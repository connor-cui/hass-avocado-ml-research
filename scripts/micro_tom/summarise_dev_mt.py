"""Development decision rule (protocol v1.0 section 10) and per-fold categories (sections 11.2/11.3), computed from
saved leave-one-lab-out fold files instead of by hand.

    python -I scripts/micro_tom/summarise_dev_mt.py lolo_primary_mt [lolo_sens_grid_mt ...]
    python -I scripts/micro_tom/summarise_dev_mt.py --variant lolo_V2_mt --package lolo_primary_mt

Package vs comparator: margin m = 10 % of the comparator's mean development lab score in the same set.
Variant vs package: margin m_dev = 10 % of the package's mean development lab score; d = S_variant - S_package.
A fold is a win if d(T) < -margin at every grid temperature, a loss if d(T) > +margin at every T, else a tie.
"""
import sys
sys.path.insert(0, r"D:Connor's_DriveCodex_Editing.venvibsite-packages")
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import argparse
import itertools
import json
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2] / "results" / "micro_tom_fit"


def folds(tag):
    out = {}
    for p in sorted(R.glob(f"lolo_{tag}_P*.json")):
        d = json.loads(p.read_text())
        if d.get("lab_cold"):
            out[d["held"]] = d
    return out


def category(d_t, margin):
    d_t = np.asarray(d_t, float)
    if np.all(d_t < -margin):
        return "win"
    if np.all(d_t > margin):
        return "loss"
    return "tie"


def sign_flip_p(gains):
    gains = np.asarray(gains, float)
    obs = gains.mean()
    flips = [np.mean(gains * np.array(s)) for s in itertools.product([1, -1], repeat=len(gains))]
    return float(np.mean([f >= obs - 1e-12 for f in flips]))


def decide(rows, ref_mean):
    margin = 0.10 * ref_mean
    gains = [-r["d"] for r in rows]
    cats = [category(r["d_T"], margin) for r in rows]
    need = int(np.ceil(0.75 * len(rows)))
    checks = {
        "mean_gain": float(np.mean(gains)),
        "mean_gain_ok": bool(np.mean(gains) >= margin),
        "folds_improved": int(sum(c == "win" for c in cats)),
        "folds_needed": need,
        "improved_ok": bool(sum(c == "win" for c in cats) >= need),
        "worst_d": float(max(r["d"] for r in rows)),
        "no_fold_worse_ok": bool(max(r["d"] for r in rows) <= 3 * margin),
        "sign_flip_p": sign_flip_p(gains),
    }
    checks["passes"] = bool(len(rows) >= 2 and checks["mean_gain_ok"] and checks["improved_ok"]
                            and checks["no_fold_worse_ok"])
    return margin, cats, checks


def package_vs_comparator(tag):
    f = folds(tag)
    rows = [{"held": h, **{k: f[h]["lab_cold"][k] for k in ("S_model", "S_comp", "d", "d_T")}} for h in sorted(f)]
    ref = float(np.mean([r["S_comp"] for r in rows]))
    margin, cats, checks = decide(rows, ref)
    for r, c in zip(rows, cats):
        r["category"] = c
    return {"tag": tag, "comparison": "package vs comparator", "margin": margin, "folds": rows, "rule": checks}


def variant_vs_package(var, pkg):
    fv, fp = folds(var), folds(pkg)
    rows = []
    for h in sorted(set(fv) & set(fp)):
        sv, sp = np.asarray(fv[h]["lab_cold"]["S_model_T"]), np.asarray(fp[h]["lab_cold"]["S_model_T"])
        rows.append({"held": h, "S_variant": fv[h]["lab_cold"]["S_model"], "S_package": fp[h]["lab_cold"]["S_model"],
                     "d": fv[h]["lab_cold"]["S_model"] - fp[h]["lab_cold"]["S_model"], "d_T": list(sv - sp)})
    ref = float(np.mean([r["S_package"] for r in rows]))
    margin, cats, checks = decide(rows, ref)
    for r, c in zip(rows, cats):
        r["category"] = c
    return {"tag": var, "package": pkg, "comparison": "variant vs package", "margin": margin, "folds": rows,
            "rule": checks}


def show(s):
    print(f"\n{s['tag']}  ({s['comparison']}; margin {s['margin']:.3f})")
    for r in s["folds"]:
        a, b = ("S_model", "S_comp") if "S_comp" in r else ("S_variant", "S_package")
        print(f"  {r['held']}: {a} {r[a]:.3f}  {b} {r[b]:.3f}  d {r['d']:+.3f}  "
              f"d(T) {min(r['d_T']):+.3f}..{max(r['d_T']):+.3f}  {r['category']}")
    c = s["rule"]
    print(f"  mean gain {c['mean_gain']:+.3f} (ok {c['mean_gain_ok']}); improved {c['folds_improved']}/"
          f"{c['folds_needed']} needed; worst d {c['worst_d']:+.3f} (ok {c['no_fold_worse_ok']}); "
          f"sign-flip p {c['sign_flip_p']:.3f}; PASSES {c['passes']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tags", nargs="*")
    ap.add_argument("--variant", nargs="*", default=[])
    ap.add_argument("--package", default="lolo_primary_mt")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = [package_vs_comparator(t) for t in a.tags] + [variant_vs_package(v, a.package) for v in a.variant]
    for s in out:
        show(s)
    if a.out:
        (R / a.out).write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
