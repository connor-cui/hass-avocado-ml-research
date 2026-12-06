"""Effect sizes with uncertainty, a three-way Bayesian verdict and selection-adjusted scores (2026-12-06).

AI-written code (Claude), from the research review "Ailsa Craig fixes after X4 rerun" (evaluation design). It
does not replace the dev effect rule in stage4_ml/stage5_compare; it reports what the rule hides with 4-5 labs:
  * every candidate against the HARDEST baseline of its task (lowest mean among the template, mean-curve and
    naive baselines, sensitivities excluded; the functional mean is included since 2026-12-06);
  * mean per-lab gain, relative gain, t interval, labs improved, and the range of the mean gain when each lab
    is dropped in turn (one lab can carry a 4-lab result);
  * a three-way Bayesian verdict on the mean per-lab gain mu (Benavoli et al. 2017, JMLR 18(77); hierarchical
    form as in Corani et al. 2017): d_lab ~ N(mu, tau^2), mu ~ N(0, 1), tau ~ half-normal(s0), evaluated on a
    grid. Region of practical equivalence (ROPE) = +/-10 % of the baseline score (the rule's margin).
    "better" / "equivalent" / "worse" if that posterior probability >= 0.95, else "undetermined"; s0 = 0.15,
    0.3, 0.6 (Roever et al. 2021 show the heterogeneity prior matters with 2-5 units), and the verdict is
    reported as "prior-sensitive" unless all three agree. The model ignores within-lab sampling error, so it is
    an approximation;
  * selection adjustment for having picked the best of many candidates after seeing the folds: Tibshirani &
    Tibshirani (2009, doi:10.1214/08-AOAS224) bias estimate, and a nested re-pick (for each held-out lab the
    candidate is chosen on the other labs only, then scored on the held-out lab).
Critique B (2026-12-06) additions: posterior-predictive P(better / worse on a new lab) and the posterior median
between-lab SD (the mean-gain probabilities overstate what to expect on the next lab); gain without the
temperature-transfer fold (MA16 in the 4-lab set); a note when the ROPE is below the between-lab SD.
Leaky candidates (second-order leak: KRR, recalibration, LOLO-chosen blend weight) are reported but kept out of
the selection set. Inputs: stage4{sfx}_{warm,cold}_per_lab.csv and stage5{sfx}_{warm,cold}_per_lab.csv.
Outputs: effect_report{sfx}.csv and effect_report{sfx}_selection.csv. Exploratory and descriptive.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import stage4_ml as S  # noqa: E402

OUT = S.OUT
SFX = S.SFX
BASE_PREFIX = ("Template", "Mean curve", "Naive")
PRIOR_SCALES = (0.15, 0.3, 0.6)
MU = np.linspace(-2.0, 2.0, 1601)
TAU = np.linspace(1e-3, 2.0, 600)


def per_lab_table(kind):
    t = {}
    for stage in ("stage4", "stage5"):
        p = OUT / f"{stage}{SFX}_{kind.lower()}_per_lab.csv"
        S.require(p)
        if p.exists():
            d = pd.read_csv(p, index_col=0)
            for c in d.columns:
                t[c] = d[c]                    # stage5 overrides identical names (same predictions)
    return pd.DataFrame(t)


def _base_family(name):
    # a name starting with a baseline prefix that blends in Gwanpua is a stage-4 candidate (fixed 2026-12-06)
    return name.startswith(BASE_PREFIX) and "Gwanpua" not in name


def is_baseline(name):
    return _base_family(name) and "[sensitivity]" not in name and "[prior SD" not in name


def is_candidate(name):
    return not (_base_family(name) or name.startswith("Control") or "[sensitivity]" in name)


def is_leaky(name):
    return any(x in name for x in S.LEAKY)


def bayes_probs(d, rope, s0):
    """P(mu > rope), P(|mu| <= rope), P(mu < -rope) for d_i ~ N(mu, tau^2), mu ~ N(0,1), tau ~ HN(s0)."""
    d = np.asarray(d, float)
    M, T = np.meshgrid(MU, TAU, indexing="ij")
    ll = stats.norm.logpdf(d[None, None, :], M[..., None], T[..., None]).sum(-1)
    lp = ll + stats.norm.logpdf(M, 0, 1) + stats.halfnorm.logpdf(T, scale=s0)
    p = np.exp(lp - lp.max()).sum(1)
    p /= p.sum()
    return float(p[MU > rope].sum()), float(p[np.abs(MU) <= rope].sum()), float(p[MU < -rope].sum())


def bayes_new_lab(d, rope, s0):
    """Critique B (2026-12-06): posterior-predictive probabilities for the gain on a NEW lab,
    d_new ~ N(mu, tau^2) averaged over the joint posterior of (mu, tau); plus the posterior median of tau.
    The mean-gain probabilities above say nothing about how a method does on the next lab when tau is large."""
    d = np.asarray(d, float)
    M, T = np.meshgrid(MU, TAU, indexing="ij")
    ll = stats.norm.logpdf(d[None, None, :], M[..., None], T[..., None]).sum(-1)
    lp = ll + stats.norm.logpdf(M, 0, 1) + stats.halfnorm.logpdf(T, scale=s0)
    w = np.exp(lp - lp.max())
    w /= w.sum()
    pb = float((w * stats.norm.sf(rope, M, T)).sum())
    pw = float((w * stats.norm.cdf(-rope, M, T)).sum())
    ct = np.cumsum(w.sum(0))
    return pb, pw, float(TAU[np.searchsorted(ct, 0.5)])


def three_way(pb, pe, pw, thr=0.95):
    return "better" if pb >= thr else "equivalent" if pe >= thr else "worse" if pw >= thr else "undetermined"


def compare(base, cand):
    labs = base.index.intersection(cand.index)
    b, c = base[labs].astype(float), cand[labs].astype(float)
    ok = b.notna() & c.notna()
    b, c = b[ok], c[ok]
    d = b - c
    n = len(d)
    rope = 0.10 * b.mean()
    half = stats.t.ppf(0.975, n - 1) * d.std(ddof=1) / np.sqrt(n) if n > 1 else np.nan
    drop = [d.drop(lab).mean() for lab in d.index] if n > 2 else [np.nan]
    verdicts, probs = [], {}
    for s0 in PRIOR_SCALES:
        pb, pe, pw = bayes_probs(d.to_numpy(), rope, s0)
        verdicts.append(three_way(pb, pe, pw))
        probs[s0] = (pb, pe, pw)
    pb, pe, pw = probs[0.3]
    nb, nw, tau_med = bayes_new_lab(d.to_numpy(), rope, 0.3)
    tt = [lab for lab in S.temperature_transfer_folds() if lab in d.index]
    no_tt = ({f"Mean gain without {'+'.join(tt)}": d.drop(tt).mean(),
              f"Labs improved without {'+'.join(tt)}": f"{int((d.drop(tt) > 0).sum())}/{n - len(tt)}"}
             if tt and n - len(tt) >= 2 else {})
    return {"Labs": n, "Baseline mean": b.mean(), "Candidate mean": c.mean(), "Mean gain": d.mean(),
            "Relative gain": d.mean() / b.mean(), "t 95% CI low": d.mean() - half, "t 95% CI high": d.mean() + half,
            "Labs improved": f"{int((d > 0).sum())}/{n}", "Drop-one-lab gain min": min(drop),
            "Drop-one-lab gain max": max(drop), "ROPE (+/-10 % of baseline)": rope,
            "P(better)": pb, "P(equivalent)": pe, "P(worse)": pw,
            "Bayesian verdict": verdicts[1] if len(set(verdicts)) == 1 else f"prior-sensitive ({'/'.join(verdicts)})",
            "P(better on a new lab)": nb, "P(worse on a new lab)": nw, "Between-lab SD of gain (posterior median)": tau_med,
            "Note": ("the ROPE is smaller than the between-lab SD, so 'equivalent' is nearly unreachable and "
                     "'undetermined' means 'cannot tell'; within-lab error is ignored") if tau_med > rope else "",
            **no_tt}


def selection(tab, cands):
    """Tibshirani-Tibshirani bias and nested re-pick for the best of `cands` (per-lab error table)."""
    # candidates missing a lab (e.g. temperature-level methods on a single-temperature fold) leave the selection
    # set; dropping the lab instead would score every candidate on fewer labs (fixed 2026-12-06)
    E = tab[cands].astype(float).dropna(axis=1, how="any")
    # identical per-lab scores under two names (e.g. "Extension tail" and "Extension tail (v2)") are one model:
    # count it once in the selection set (fixed 2026-12-06; applied here only, so a baseline is never dropped)
    E = E.loc[:, ~E.round(10).T.duplicated().to_numpy()]
    best = E.mean().idxmin()
    bias = float((E[best] - E.min(axis=1)).mean())
    picks, scores = [], []
    for lab in E.index:
        k = E.drop(lab).mean().idxmin()
        picks.append(f"{lab}: {k}")
        scores.append(E.loc[lab, k])
    return {"Candidates in selection set": E.shape[1], "Labs": E.shape[0], "Best raw candidate": best, "Raw score": E[best].mean(),
            "TT2009 bias": bias, "TT2009 adjusted score": E[best].mean() + bias,
            "Nested re-pick score": float(np.mean(scores)), "Nested picks": "; ".join(picks)}


def main():
    rows, sel = [], []
    for kind in ("Warm", "Cold"):
        tab = per_lab_table(kind)
        bases = [c for c in tab.columns if is_baseline(c)]
        hard = tab[bases].mean().idxmin()
        for c in tab.columns:
            if c == hard or not (is_candidate(c) or is_baseline(c) or c.startswith("Control")):
                continue
            role = "candidate" if is_candidate(c) else ("baseline" if is_baseline(c) else "control")
            r = {"Task": kind, "Model": c, "Role": role, "Hardest baseline": hard,
                 "Leaky (second-order)": is_leaky(c), **compare(tab[hard], tab[c])}
            rows.append(r)
        cands = [c for c in tab.columns if is_candidate(c) and not is_leaky(c)]
        if S.single_temperature_folds():   # second critique (reviewer A): same exclusion as the stage-4 PRIMARY pool
            cands = [c for c in cands if not any(x in c for x in S.TEMP_DEPENDENT + ("temperature level",))]
        sel.append({"Task": kind, "Hardest baseline": hard, "Baseline score": tab[hard].mean(),
                    **selection(tab, cands)})
    rep = pd.DataFrame(rows).sort_values(["Task", "Role", "Candidate mean"])
    rep.insert(0, "Development set", S.F.DEV_SET_ID)
    rep.to_csv(OUT / f"effect_report{SFX}.csv", index=False)
    sl = pd.DataFrame(sel)
    sl.insert(0, "Development set", S.F.DEV_SET_ID)
    sl.to_csv(OUT / f"effect_report{SFX}_selection.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
    print(rep[["Task", "Model", "Role", "Candidate mean", "Mean gain", "Labs improved", "Bayesian verdict"]]
          .round(3).to_string(index=False))
    print(sl.drop(columns=["Nested picks"]).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
