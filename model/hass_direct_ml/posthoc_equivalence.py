"""POST HOC (7 Dec 2026), after reports/Hass ML research grade review.md (gap 7): what can the 10 barrels say about
EQUIVALENCE? No equivalence margin was preregistered in P0, Study 3i or Study 3m, so no equivalence claim is made here.
For each paired barrel-level comparison already reported, this script gives:
  - the 90% t-interval (the TOST interval) and the SMALLEST symmetric margin at which equivalence would be declared;
  - that margin as a fraction of the comparator's mean interval score;
  - the minimum detectable effect (two-sided alpha 0.05, power 0.8, paired t with 9 df);
  - the exact sign-flip permutation p-value (all 2^10 sign patterns);
  - the number of barrels a 10/20/30% margin would need (normal approximation, same SD, true difference 0);
  - a four-way label: better / worse / inconclusive (no margin was preset, so 'equivalent' is never assigned).
Reads only saved scorecards (no model is refitted). AI-written (Claude).  python posthoc_equivalence.py
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
OUT = HERE / "results_equivalence"


def load():
    m = json.loads((HERE / "results_study3m/scorecard.json").read_text(encoding="utf-8"))
    i = json.loads((HERE / "results_study3i/scorecard.json").read_text(encoding="utf-8"))
    p = json.loads((HERE / "results_P0/scorecard.json").read_text(encoding="utf-8"))
    ph = json.loads((HERE / "results_P0/posthoc.json").read_text(encoding="utf-8"))
    fm, fi, fp = m["forecasters"], i["forecasters"], p["forecasters"]

    def diff(a, b):
        return {k: a[k] - b[k] for k in b}

    comps = {
        "3m: F1m (hierarchical) - F4 (GP)": (m["primary"]["per_barrel_diff"], fm["F4_gp_cvconformal"]),
        "3m: F5m (shared refit) - F4 (GP)": (diff(fm["F5m_refit_cvconformal"]["per_barrel_is90"], fm["F4_gp_cvconformal"]["per_barrel_is90"]), fm["F4_gp_cvconformal"]),
        "3m: F6m (published) - F4 (GP)": (diff(fm["F6m_published_cvconformal"]["per_barrel_is90"], fm["F4_gp_cvconformal"]["per_barrel_is90"]), fm["F4_gp_cvconformal"]),
        "3i: F1 (hierarchical) - F4 (GP)": (i["primary"]["per_barrel_diff"], fi["F4_gp_cvconformal"]),
        "3i: F5 (shared refit) - F4 (GP)": (diff(fi["F5_refit_cvconformal"]["per_barrel_is90"], fi["F4_gp_cvconformal"]["per_barrel_is90"]), fi["F4_gp_cvconformal"]),
        "P0 (leaky replay): A1 (hierarchical) - A4 (GP)": (ph["C1_per_barrel"]["diff_A1_minus_A4"], fp["A4_gp_conformal"]),
        "P0 (leaky replay): A5 (shared refit) - A4 (GP)": (diff(fp["A5_refit_conformal"]["per_barrel_is90"], fp["A4_gp_conformal"]["per_barrel_is90"]), fp["A4_gp_conformal"]),
    }
    return comps


def signflip_p(d):
    obs = abs(d.mean())
    pats = np.array(list(itertools.product((-1, 1), repeat=len(d))))
    return float(np.mean(np.abs((pats * d).mean(1)) >= obs - 1e-12))


def analyse(d, ref_mean):
    n = len(d)
    mean, sd = float(d.mean()), float(d.std(ddof=1))
    se = sd / np.sqrt(n)
    t90, t95, t80 = stats.t.ppf(0.95, n - 1), stats.t.ppf(0.975, n - 1), stats.t.ppf(0.8, n - 1)
    lo90, hi90 = mean - t90 * se, mean + t90 * se
    lo95, hi95 = mean - t95 * se, mean + t95 * se
    margin = max(abs(lo90), abs(hi90))
    z90, z80 = stats.norm.ppf(0.95), stats.norm.ppf(0.8)
    need = {f"{int(f * 100)}%": int(np.ceil(((z90 + stats.norm.ppf(0.9)) * sd / (f * ref_mean)) ** 2))
            for f in (0.1, 0.2, 0.3)}                     # TOST, 80% power at true diff 0: (z_{1-a} + z_{1-b/2})^2 sd^2 / margin^2
    label = "better (lower IS)" if hi95 < 0 else ("worse (higher IS)" if lo95 > 0 else "inconclusive")
    return dict(n_barrels=n, mean_diff=mean, sd_diff=sd, t95=[lo95, hi95], tost_ci90=[lo90, hi90],
                smallest_equivalence_margin=margin, margin_as_fraction_of_comparator=margin / ref_mean,
                comparator_mean_is90=ref_mean, mde_80pct_power=float((t95 + t80) * se),
                signflip_p_exact=signflip_p(d), barrels_needed_for_equivalence_margin=need, label=label,
                per_barrel=d.round(3).tolist())


def main():
    OUT.mkdir(exist_ok=True)
    res = {"note": ("POST HOC (7 Dec 2026). No equivalence margin was preregistered, so no comparison is labelled "
                    "'equivalent'; 'smallest_equivalence_margin' is the margin a TOST at alpha 0.05 would have needed. "
                    "Interval scores (90%) on log(efflux + 0.01), lower is better; differences are row minus GP. "
                    "P0 rows are measured-outlet replays (leaky), kept only for comparison."),
           "comparisons": {}}
    for name, (pb, ref) in load().items():
        d = np.array([pb[k] for k in sorted(pb)], dtype=float)
        res["comparisons"][name] = analyse(d, float(ref["interval_score_90"]))
    (OUT / "tost.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    for k, v in res["comparisons"].items():
        print(f"{k:50s} diff {v['mean_diff']:+.2f}  90%CI [{v['tost_ci90'][0]:+.2f},{v['tost_ci90'][1]:+.2f}]  "
              f"margin {v['smallest_equivalence_margin']:.2f} ({100 * v['margin_as_fraction_of_comparator']:.0f}%)  "
              f"MDE {v['mde_80pct_power']:.2f}  signflip p {v['signflip_p_exact']:.3f}  need {v['barrels_needed_for_equivalence_margin']}  {v['label']}")


if __name__ == "__main__":
    main()
