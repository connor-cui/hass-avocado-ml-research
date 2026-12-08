"""Score blind holdout 2 (protocol_holdout2.json) once. Inputs: frozen_holdout2.npz, extracted2.json:
{"batches": {"<season>_<harvest>": {"16": {"A": d|null|">8", "B": ...}, "21": {...}, "25": {...}}}, "last_day": 8}
where a value is days to 50% ripe, null = missing, or the string ">L" = right-censored at L days. AI-written (Claude).
  python score_holdout2.py -> results/score2.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hass_blind_holdout"))
import hardest_baseline as H  # noqa: E402

LN2 = math.log(2)
KEY_IDX = 2                       # firmness_below_15N_day


def load():
    z = np.load(HERE / "frozen_holdout2.npz")
    return {k: z[k] for k in z.files}


def pred(fz, model, T):
    j = list(fz["temps"]).index(T)
    c = fz[f"{model}_central_c0.0"]
    central = float(c[j, KEY_IDX] / c[1, KEY_IDX])
    lo, hi = [], []
    for ch in (0.0, 0.1):
        D = fz[f"{model}_draws_c{ch}"][:, :, KEY_IDX]
        r = D[:, j] / D[:, 1]
        r = r[np.isfinite(r)]
        lo.append(np.quantile(r, 0.05))
        hi.append(np.quantile(r, 0.95))
    return central, (float(min(lo)), float(max(hi)))


def value(e, which):
    """-> (days, censored_bound) ; days None if censored or missing."""
    vals = [e.get(w) for w in (("A", "B") if which == "mean" else (which,))]
    vals = [v for v in vals if v is not None]
    if not vals:
        return None, None
    cens = [float(v[1:]) for v in vals if isinstance(v, str) and v.startswith(">")]
    nums = [float(v) for v in vals if not isinstance(v, str)]
    if cens and not nums:
        return None, max(cens)
    if cens and nums:                 # digitisers disagree on censoring: treat as censored at the larger bound (conservative)
        return None, max(cens + nums)
    return float(np.mean(nums)), None


def score(fz, ext, which):
    fit_t3 = json.loads((HERE.parent / "hass_blind_holdout" / "results" / "hardest_baseline.json").read_text(encoding="utf-8"))["fitted_Ea_J_mol"]["FIT-T3"]
    rows = []
    for b, d in ext["batches"].items():
        d21, c21 = value(d["21"], which)
        if d21 is None:
            rows.append(dict(batch=b, usable=False, note="21 C censored or missing"))
            continue
        row = dict(batch=b, usable=True, d21=d21)
        for T in (16.0, 25.0):
            dT, cT = value(d[f"{T:g}"], which)
            entry = {}
            for m in ("ORIGINAL", "CAPPED"):
                entry[m] = dict(zip(("central", "interval90"), pred(fz, m, T)))
            entry["Q10=2"] = dict(central=math.exp((21 - T) / 10 * LN2))
            entry["FIT-T3"] = dict(central=H.ratio(fit_t3, T, 21.0))
            entry["BLIND"] = dict(central=1.0)
            if dT is not None:
                r = dT / d21
                entry["observed"] = r
                for m, v in entry.items():
                    if isinstance(v, dict):
                        v["err"] = abs(math.log(r / v["central"]))
                        if "interval90" in v:
                            v["inside"] = bool(v["interval90"][0] <= r <= v["interval90"][1])
            elif cT is not None:
                entry["observed_lower_bound"] = cT / d21
            row[f"T{T:g}"] = entry
        rows.append(row)
    use = [r for r in rows if r["usable"]]

    def compare(T, a, b):
        k = f"T{T:g}"
        unc = [r for r in use if "observed" in r[k]]
        cen = [r for r in use if "observed_lower_bound" in r[k]]
        wins = sum(r[k][a]["err"] < r[k][b]["err"] for r in unc)
        for r in cen:                       # censored: a model 'wins' if its central >= bound and the other's is not
            lb = r[k]["observed_lower_bound"]
            wins += int(r[k][a]["central"] >= lb and r[k][b]["central"] < lb)
        n = len(unc) + len(cen)
        ma = float(np.mean([r[k][a]["err"] for r in unc])) if unc else float("nan")
        mb = float(np.mean([r[k][b]["err"] for r in unc])) if unc else float("nan")
        need = math.ceil(0.75 * n) if n else 0
        losses = sum(r[k][b]["err"] < r[k][a]["err"] for r in unc) + sum(
            int(r[k][b]["central"] >= r[k]["observed_lower_bound"] and r[k][a]["central"] < r[k]["observed_lower_bound"]) for r in cen)
        verdict = (f"{a} BETTER" if n and wins >= need and (not unc or ma < mb) else
                   f"{b} BETTER" if n and losses >= need and (not unc or mb < ma) else "NO CLEAR DIFFERENCE")
        return dict(n=n, n_uncensored=len(unc), n_censored=len(cen), mean_err={a: ma, b: mb}, wins=wins, losses=losses, verdict=verdict)

    cov = {}
    for T in (16.0, 25.0):
        k = f"T{T:g}"
        for m in ("ORIGINAL", "CAPPED"):
            ins = [r[k][m]["inside"] for r in use if "observed" in r[k]]
            cov[f"{m}@{T:g}"] = dict(inside=int(sum(ins)), n=len(ins))
    return dict(rows=rows, n_usable=len(use),
                P1_capped_vs_original_25C=compare(25.0, "CAPPED", "ORIGINAL"),
                P2_original_vs_blind_16C=compare(16.0, "ORIGINAL", "BLIND"),
                secondary=dict(coverage=cov, original_vs_q10_16C=compare(16.0, "ORIGINAL", "Q10=2"),
                               original_vs_fit_16C=compare(16.0, "ORIGINAL", "FIT-T3"),
                               capped_vs_original_16C=compare(16.0, "CAPPED", "ORIGINAL"),
                               capped_vs_blind_25C=compare(25.0, "CAPPED", "BLIND"),
                               original_vs_blind_25C=compare(25.0, "ORIGINAL", "BLIND")))


def main():
    fz = load()
    ext = json.loads((HERE / "extracted2.json").read_text(encoding="utf-8"))
    out = {w: score(fz, ext, w) for w in ("mean", "A", "B")}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "score2.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for w, r in out.items():
        print(w, "usable", r["n_usable"], "| P1", r["P1_capped_vs_original_25C"]["verdict"], r["P1_capped_vs_original_25C"]["mean_err"],
              r["P1_capped_vs_original_25C"]["wins"], "/", r["P1_capped_vs_original_25C"]["n"],
              "| P2", r["P2_original_vs_blind_16C"]["verdict"], r["P2_original_vs_blind_16C"]["mean_err"])


if __name__ == "__main__":
    main()
