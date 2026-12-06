"""Stage 4: verified machine-learning additions and model comparison on leave-one-lab-out predictions.

Works only from the saved out-of-lab predictions (`lolo_<tag>_points.csv`). Correction (double critique,
2026-12-04): STACK, recalibration and KRR train on the other labs' out-of-fold predictions, and each of
those came from a fold fit that included the held-out lab, so they have a second-order leak (not nested;
it favours these additions). The fixed 25% blend is unaffected. Task scored: warm start (first 2 points of each series known; score points 3+)
and cold start (all points). Metric: per-lab mean of series log(y+0.1) RMSE, labs weighted equally.

Additions to the current (unchanged Gwanpua) model:
  STACK   log-space blend w*mechanistic + (1-w)*template; w picked on the other 7 labs only.
  KRR     residual kernel ridge on (25 C-equivalent day, log predicted level); RBF kernel; length scale
          and ridge chosen by inner leave-one-lab-out on the 7 training labs; heavily shrunk grid.
Baselines: naive, empirical template, population mean curve (fix 13, see baseline_meancurve.py).
Controls: KRR with residual targets shuffled across training labs (should not help).
Decision rule (fixed in docs/ailsa_craig_fit_plan.md, adapted to 8 labs): an addition "works" if the
mean per-lab improvement over its parent is >= 10% of the parent's error, the lab-bootstrap 95% CI of
the improvement excludes 0, >= 6 of 8 labs improve, no lab is worse by more than 3x the margin, and it
beats its shuffled control. Repaired rule (fix 14, 2026-12-03): t(7) interval and exact sign-flip test
with Holm adjustment replace the percentile bootstrap; one primary comparison per task against the best
baseline. Locked test sets are scored separately, once, at the end.
Screened set (2026-12-05): 5 labs, so the counts above become 4 of 5 labs and t(n-1) = t(4); the deciding
rule is now the dev effect rule (docs/ailsa_craig_fit_plan.md amendment): p-values are descriptive only.
Censored points (fit_ac.CENSORED) are scored as exact values here (convention; reviewer A checked that
dropping them or scoring them as intervals changes no verdict).
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "ailsa_craig_fit"
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
C = 0.1
RNG = np.random.default_rng(2026)


SFX = F.RUN_SUFFIX              # development set suffix (fit_ac.DEV_SETS; "_x4" primary, "_scr" sensitivity)
TAG = "qss_k15_lw" + SFX       # fix 20 (2026-12-04): parent refitted with per-lab weights
PARENT = "Mechanistic v2"     # fixes 1, 15, 16: gap-pooled f0, empirical warm prior, f0-averaged cold
BLEND_W = 0.25                # fix 26: fixed weight on Gwanpua in the template blend
KRR_LS = (0.5, 1.0, 2.0, 4.0, 8.0)
KRR_LAM = (0.3, 1.0, 3.0, 10.0, 30.0)


def require(path):
    """Fix 2026-12-06 (code audit item 5): an expected input that is missing used to be skipped silently, which
    also changed the Holm family. Now it raises, unless AC_ALLOW_MISSING=1 (then a warning is printed)."""
    import os
    path = Path(path)
    if path.exists():
        return True
    if os.environ.get("AC_ALLOW_MISSING") == "1":
        print(f"WARNING: expected input missing, skipped: {path.name}", flush=True)
        return False
    raise FileNotFoundError(f"expected input missing: {path} (set AC_ALLOW_MISSING=1 to skip it knowingly)")


def load_points(tag):
    p = pd.read_csv(OUT / f"lolo_{tag}_points.csv")
    extra = set(p["Series"]) - set(F.DEV_SERIES)
    if extra:                                  # fix 2026-12-06: never mix another development set's outputs
        raise ValueError(f"lolo_{tag}_points.csv has series outside {F.DEV_SET_ID}: {sorted(extra)}")
    return p


def single_temperature_folds():
    """Held-out labs whose training labs all share one temperature (fix 2026-12-06, code audit item 4). In those
    folds Ea and kclim_ref are collinear and a temperature-level regression has no slope, so temperature-dependent
    variants carry no information there. x4: MA16 (the only 25 C lab)."""
    series = F.load_series(F.DEV_SERIES)
    labs = sorted({s["lab"] for s in series})
    return [h for h in labs if len({s["temp"] for s in series if s["lab"] != h}) < 2]


_TT = None


def temperature_transfer_folds():
    """Held-out labs whose temperature no training lab has (critique B, 2026-12-06). Every method predicts these
    folds by temperature transfer, so a result carried by them is a temperature result, not a general one.
    x4: MA16 (the only 25 C lab); scr: none (ITO21 is taken as 25 C, an assumption)."""
    global _TT
    if _TT is None:
        series = F.load_series(F.DEV_SERIES)
        labs = sorted({s["lab"] for s in series})
        _TT = [h for h in labs if not ({s["temp"] for s in series if s["lab"] == h}
                                       & {s["temp"] for s in series if s["lab"] != h})]
    return _TT


# Cold PRIMARY bar (2026-12-06): the better (lower mean) of the kernel mean curve and the functional mean.
COLD_BARS = ("Mean curve (h=2 d)", "Mean curve, functional (flat ends)")
TEMP_DEPENDENT = ("Variant Ea free", "Temperature-explicit level", "Ea free")   # name fragments
LEAKY = ("KRR", "recalibration", "nested LOLO", "LOLO-chosen")                 # second-order leak (not nested)


def verdict(effect, beats_control):
    """Fix 2026-12-06 (code audit item 2): the plan requires a control, but most rows have none, so the old
    True/False column was False by construction. State which part failed."""
    if not effect:
        return "effect not met"
    if beats_control is None:
        return "effect met; no control available (cannot 'work' under the plan)"
    return "WORKS (effect met, beats control)" if beats_control else "effect met; fails its control"


def _err(d, col, c=C):
    return (np.log(d["y"] + c) - np.log(d[col].clip(lower=0) + c)) ** 2


def lab_scores(df, col, warm=True, start=None, c=C, how="series"):
    """Per-lab error for prediction column `col` (log(y + c) RMSE).
    how = "series" (primary): series RMSE, then mean over the lab's series.
          "points": RMSE pooled over all the lab's scored points (fix 20 sensitivity).
    start: first scored index (warm k=2 -> 2, warm k=3 -> 3, cold -> 0)."""
    start = (2 if warm else 0) if start is None else start
    d = df[df["Index"] >= start].dropna(subset=[col])
    d = d.assign(e=_err(d, col, c))
    if how == "points":
        return d.groupby("Held-out lab")["e"].mean().pow(0.5)
    s = d.groupby(["Held-out lab", "Series"])["e"].mean().pow(0.5)
    return s.groupby("Held-out lab").mean()


def series_weighted(df, col, warm=True, start=None):
    """Fix 20 sensitivity: mean over series of series RMSE, ignoring labs."""
    start = (2 if warm else 0) if start is None else start
    d = df[df["Index"] >= start].dropna(subset=[col])
    return float(d.assign(e=_err(d, col)).groupby("Series")["e"].mean().pow(0.5).mean())


def n_scored(df, col, start):
    return df[df["Index"] >= start].dropna(subset=[col]).groupby("Held-out lab").size()


# ------------------------------------------------------------------------------------------ additions
def stack(mech, tmpl, kind):
    """Blend per held-out lab with w chosen on the other labs (grid 0..1)."""
    col = f"{kind} pred"
    m = mech.set_index(["Held-out lab", "Series", "Index"])
    t = tmpl.set_index(["Held-out lab", "Series", "Index"])[col].rename("tmpl")
    d = m.join(t).reset_index()
    out, weights = [], {}
    grid = np.linspace(0, 1, 21)
    for lab in d["Held-out lab"].unique():
        tr = d[d["Held-out lab"] != lab]
        best_w, best_e = 1.0, np.inf
        for w in grid:
            tr = tr.assign(b=np.exp(w * np.log(tr[col].clip(lower=0) + C) + (1 - w) * np.log(tr["tmpl"].clip(lower=0) + C)) - C)
            e = lab_scores(tr, "b", warm=(kind == "Warm")).mean()
            if e < best_e:
                best_w, best_e = w, e
        te = d[d["Held-out lab"] == lab].copy()
        te["pred"] = np.exp(best_w * np.log(te[col].clip(lower=0) + C) + (1 - best_w) * np.log(te["tmpl"].clip(lower=0) + C)) - C
        weights[lab] = best_w
        out.append(te)
    return pd.concat(out), weights


def fixed_blend(mech, partner, kind, w=BLEND_W, col_partner=None):
    """Fix 26: log-space blend w*Gwanpua + (1-w)*partner with w fixed a priori (no second-level fit)."""
    col = f"{kind} pred"
    m = mech.set_index(["Held-out lab", "Series", "Index"])
    t = partner.set_index(["Held-out lab", "Series", "Index"])[col_partner or col].rename("partner")
    d = m.join(t).reset_index()
    d["pred"] = np.exp(w * np.log(d[col].clip(lower=0) + C) + (1 - w) * np.log(d["partner"].clip(lower=0) + C)) - C
    return d


def recalibrate(mech, kind, how):
    """Fix 25 competitors to KRR, trained on the other labs only: "bias" adds the mean training residual;
    "linear" regresses observed on predicted log level over training points and applies the line."""
    col = f"{kind} pred"
    d = mech.dropna(subset=[col]).copy()
    out = []
    for lab in d["Held-out lab"].unique():
        tr = d[d["Held-out lab"] != lab]
        tr = tr[tr["Index"] >= 2] if kind == "Warm" else tr
        zp, zo = np.log(tr[col].clip(lower=0) + C), np.log(tr["y"] + C)
        te = d[d["Held-out lab"] == lab].copy()
        zt = np.log(te[col].clip(lower=0) + C)
        if how == "bias":
            te["pred"] = np.exp(zt + (zo - zp).mean()) - C
        else:
            b1, b0 = np.polyfit(zp, zo, 1)
            te["pred"] = np.exp(b0 + b1 * zt) - C
        out.append(te)
    return pd.concat(out)


def _rbf(a, b, ls):
    d2 = (((a[:, None, :] - b[None, :, :]) / ls) ** 2).sum(-1)
    return np.exp(-0.5 * d2)


def _features(d, col):
    t25 = d["t"].to_numpy() * 2 ** ((d["Temp"].to_numpy() - 25) / 10)
    lv = np.log(d[col].clip(lower=0).to_numpy() + C)
    return np.c_[t25 / 10.0, lv]


def _lab_block_shuffle(tr, r, rng):
    """Bug fix 4 (2026-12-02): lab-block permutation. Each training lab receives the residual vector of a
    different lab (a derangement), resampled to its length; within-lab structure is kept, the link between
    a lab's residuals and its own features is broken."""
    labs = tr["Held-out lab"].to_numpy()
    ul = np.unique(labs)
    if len(ul) < 2:
        return r
    while True:
        donors = rng.permutation(ul)
        if np.all(donors != ul):
            break
    out = r.copy()
    for lab, donor in zip(ul, donors):
        idx, didx = np.where(labs == lab)[0], np.where(labs == donor)[0]
        out[idx] = rng.choice(r[didx], size=len(idx), replace=len(didx) < len(idx))
    return out


def _krr_fit_predict(tr, te, col, ls, lam, shuffle=False, kind="Warm", rng=None):
    # Bug fix 7: the warm task scores points 3+, the cold task scores all points; train to match.
    tr = (tr[tr["Index"] >= 2] if kind == "Warm" else tr).dropna(subset=[col])
    X = _features(tr, col)
    r = (np.log(tr["y"] + C) - np.log(tr[col].clip(lower=0) + C)).to_numpy()
    if shuffle:
        r = _lab_block_shuffle(tr, r, rng if rng is not None else np.random.default_rng(7))
    K = _rbf(X, X, ls)
    alpha = np.linalg.solve(K + lam * np.eye(len(X)), r)
    Xt = _features(te, col)
    return _rbf(Xt, X, ls) @ alpha


def krr(mech, kind, shuffle=False, seed=11):
    col = f"{kind} pred"
    d = mech.dropna(subset=[col]).copy()
    rng = np.random.default_rng(seed)               # own RNG, independent of the bootstrap
    # Fix 25 (2026-12-04): wider grid (length scale to 8, ridge down to 0.3); boundary hits are reported.
    grid = [(ls, lam) for ls in KRR_LS for lam in KRR_LAM]
    out, chosen = [], {}
    for lab in d["Held-out lab"].unique():
        tr = d[d["Held-out lab"] != lab]
        best, best_e = None, np.inf
        for ls, lam in grid:                       # inner leave-one-lab-out on training labs
            errs = []
            for inner in tr["Held-out lab"].unique():
                itr, ite = tr[tr["Held-out lab"] != inner], tr[tr["Held-out lab"] == inner].copy()
                ite["c"] = np.exp(np.log(ite[col].clip(lower=0) + C) +
                                  _krr_fit_predict(itr, ite, col, ls, lam, shuffle, kind, rng)) - C
                errs.append(lab_scores(ite, "c", warm=(kind == "Warm")).mean())
            e = np.nanmean(errs)
            if e < best_e:
                best, best_e = (ls, lam), e
        te = d[d["Held-out lab"] == lab].copy()
        te["pred"] = np.exp(np.log(te[col].clip(lower=0) + C) +
                            _krr_fit_predict(tr, te, col, *best, shuffle, kind, rng)) - C
        chosen[lab] = best
        out.append(te)
    return pd.concat(out), chosen


# ------------------------------------------------------------------------------------------ decision rule
def sign_flip_p(diff):
    """Exact two-sided sign-flip (paired permutation) p-value for the mean of the per-lab differences."""
    d = np.asarray(diff, float)
    flips = np.array(list(itertools.product([1.0, -1.0], repeat=len(d))))
    return float((np.abs((flips * d).mean(1)) >= abs(d.mean()) - 1e-12).mean())


def holm(pvals: dict) -> dict:
    """Holm step-down adjusted p-values."""
    keys = sorted(pvals, key=pvals.get)
    m, out, run = len(keys), {}, 0.0
    for i, k in enumerate(keys):
        run = max(run, min(1.0, (m - i) * pvals[k]))
        out[k] = run
    return out


def decide(parent: pd.Series, child: pd.Series, name, control: pd.Series | None = None, n_boot=4000, seed=2026):
    """Per-lab paired comparison (positive improvement = child better).

    OLD rule (kept for comparison): gain >= 10% of parent, lab-bootstrap 95% CI > 0, >= 6/8 labs improved,
    no lab worse by > 3x the margin, beats its control.
    REPAIRED rule (critique fix 14, 2026-12-03): the same margin, labs and harm criteria, but the
    percentile bootstrap is replaced by a t(7) 95% interval and an exact sign-flip test; p-values are
    Holm-adjusted within each task's family of additions (filled in by `finalise`).
    With n labs the code uses ceil(0.75 n) labs and t(n-1); 6/8 and t(7) above are the 8-lab values."""
    rng = np.random.default_rng(seed)
    labs = parent.index.intersection(child.index)
    p, c = parent[labs], child[labs]
    diff = p - c
    n = len(diff)
    margin = 0.10 * p.mean()
    boots = [diff.sample(n, replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(n_boot)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    half = stats.t.ppf(0.975, n - 1) * diff.std(ddof=1) / np.sqrt(n)
    n_better = int((diff > 0).sum())
    worst = float(diff.min())
    beats_control = None if control is None else bool(c.mean() < control[labs].mean())
    # Critique fix (2026-12-04): the plan requires every addition to pass a control; with no control the
    # repaired verdict is False ("no control"). The effect criteria are also reported on their own.
    # Amendment (2026-12-05, after the protocol screen left 5 labs): the labs criterion is >= 75% of labs
    # (6/8 as planned; 4/5 now). With 5 labs no exact sign-flip test can reach p < 0.05 (minimum 2/32), so on
    # development folds the verdict uses the effect criteria and the control only; p-values, Holm and the t
    # interval are reported as descriptive. Significance is tested once, on locked test A.
    need = int(np.ceil(0.75 * n))
    effect = (diff.mean() >= margin) and (n_better >= need) and (worst > -3 * margin)
    # Critique B (2026-12-06): the same effect criteria with the temperature-transfer fold(s) left out.
    tt = [lab for lab in temperature_transfer_folds() if lab in diff.index]
    if tt and n - len(tt) >= 2:
        d2, p2 = diff.drop(tt), p.drop(tt)
        m2 = 0.10 * p2.mean()
        eff2 = bool((d2.mean() >= m2) and ((d2 > 0).sum() >= int(np.ceil(0.75 * len(d2)))) and (d2.min() > -3 * m2))
        no_tt = {f"Mean improvement without {'+'.join(tt)}": round(d2.mean(), 3),
                 f"Effect met without {'+'.join(tt)}": eff2}
    else:
        no_tt = {}
    core = effect and (beats_control is True)
    return {"Comparison": name, "Parent mean": round(p.mean(), 3), "Child mean": round(c.mean(), 3),
            "Mean improvement": round(diff.mean(), 3), "Required (10%)": round(margin, 3),
            "Bootstrap 95% CI": f"{lo:.3f} to {hi:.3f}",
            "t 95% CI (n-1 df)": f"{diff.mean() - half:.3f} to {diff.mean() + half:.3f}",
            "Sign-flip p": round(sign_flip_p(diff), 4), "Holm p": np.nan,
            "Labs improved": f"{n_better}/{n}", "Labs needed": need, "Worst lab change": round(worst, 3),
            "Control mean": None if control is None else round(control[labs].mean(), 3),
            "Beats control": "no control" if beats_control is None else beats_control,
            "Test-A direction": "pending",
            "Works (old rule, dev only)": bool(core and lo > 0),
            "Verdict": verdict(effect, beats_control), **no_tt,
            "_core": bool(core), "_effect": bool(effect), "_t_lo": diff.mean() - half}


def degenerate_extensions():
    """Extension names whose own parameter sits at a bound in >= half the LOLO folds (bounds_report.py)."""
    p = OUT / f"bounds_report{SFX}.csv"
    if not p.exists():
        return {}
    b = pd.read_csv(p)
    col = "Extension degenerate (own parameter at bound in >= half the folds)"
    names = {"basal": "basal", "lag": "lag", "ripe": "ripe", "tail": "tail", "ea": "Ea free", "disp": "fruit spread",
             "tobit": "censored"}
    out = {}
    if col in b:
        for tag in b.loc[b[col].astype(bool), "Tag"].unique():
            key = tag.replace("qss_k15_", "").split("_lw")[0]
            out[names.get(key, key)] = tag
    return out


def add_caveats(dec):
    """Caveat column and verdict qualifiers shared by stage 4 and stage 5 (critique fixes 2026-12-05/06)."""
    comp = dec["Comparison"].astype(str)
    cav = [[] for _ in range(len(dec))]
    verd = dec["Verdict"].astype(str).tolist()
    stf, tt, deg = single_temperature_folds(), temperature_transfer_folds(), degenerate_extensions()
    for i, c in enumerate(comp):
        cand = c.split(": ", 1)[-1].split(" vs ")[0]
        if any(x in cand for x in LEAKY):
            cav[i].append("provisional: second-order leak (trained on predictions from fits that saw the held-out lab)")
            if verd[i].startswith("WORKS"):
                verd[i] = "PROVISIONAL (effect met, beats control; second-order leak)"
        if "blend" in cand and "vs Gwanpua v2" in c:
            cav[i].append("75 % template: see the 'vs its own template' row")
            if verd[i].startswith("WORKS"):
                verd[i] = "effect met, beats control vs Gwanpua v2 only (75 % template; not evidence for the mechanism)"
        if stf and any(x in cand for x in TEMP_DEPENDENT + ("temperature level", "level, temperature")):
            cav[i].append(f"uninformative in this set: fold(s) {', '.join(stf)} train on one temperature")
        for frag, tag in deg.items():
            if f"Extension {frag}" in cand or (frag == "censored" and "ensored" in cand):
                cav[i].append(f"degenerate: own parameter at a bound in >= half the folds ({tag})")
        if tt:
            cav[i].append(f"{'+'.join(tt)} fold is a temperature transfer for every method (see 'Effect met without')")
    dec = dec.copy()
    dec["Verdict"] = verd
    dec["Caveat"] = ["; ".join(x) for x in cav]
    return dec


def finalise(rows, family):
    """Holm-adjust the sign-flip p-values within `family` (list of row indices) and set the repaired verdict."""
    adj = holm({i: rows[i]["Sign-flip p"] for i in family})
    m = len(family)
    for i, r in enumerate(rows):
        n = int(r["Labs improved"].split("/")[1])
        if i in adj:
            r["Holm p"] = round(adj[i], 4)
        p_used = r["Holm p"] if i in adj else r["Sign-flip p"]
        # Critique fix (2026-12-04): with n labs the smallest exact sign-flip p is 2/2^n, so a Holm family of
        # size m can only pass if m * 2/2^n < 0.05; report that bound and the criteria other than multiplicity.
        r["Family size"] = m if i in adj else 1
        r["Smallest achievable adjusted p"] = round(min(1.0, (m if i in adj else 1) * 2.0 / 2 ** n), 4)
        r["Effect criteria met"] = bool(r["_effect"])
        r["Works (repaired rule, dev only)"] = bool(r["_core"] and r["_t_lo"] > 0 and p_used < 0.05)
        r["Works (dev effect rule, 2026-12-05)"] = bool(r["_core"])
    return rows


def lab_mean_metric(df, col):
    """Series mean of a per-point metric (e.g. CRPS), then lab mean."""
    d = df.dropna(subset=[col])
    return d.groupby(["Held-out lab", "Series"])[col].mean().groupby("Held-out lab").mean()


def main():
    base = load_points(TAG)
    by = {m: base[base["Model"] == m].copy() for m in base["Model"].unique()}
    mech, tmpl, naive = by[PARENT], by["Template (shift+scale)"], by["Naive"]
    mc_all = pd.read_csv(OUT / f"lolo_meancurve{SFX}_points.csv")
    for m in mc_all["Model"].unique():
        by[m] = mc_all[mc_all["Model"] == m].copy()
    # 2026-12-06 (post hoc, research review): functional-mean baseline joins the baseline family, and the cold
    # PRIMARY bar is the better of it and the kernel mean curve (see COLD_BARS).
    fm_p = OUT / f"lolo_funcmean{SFX}_points.csv"
    if require(fm_p):
        fm_all = pd.read_csv(fm_p)
        for m in fm_all["Model"].unique():
            by[m] = fm_all[fm_all["Model"] == m].copy()
            mc_all = pd.concat([mc_all, fm_all[fm_all["Model"] == m]], ignore_index=True)
    exts = {}
    for name, tag in [("Extension ripe", "qss_k15_ripe_lw" + SFX), ("Extension tail", "qss_k15_tail_lw" + SFX),
                      ("Variant Ea free", "qss_k15_ea_lw" + SFX), ("Extension basal", "qss_k15_basal_lw" + SFX),
                      ("Extension lag", "qss_k15_lag_lw" + SFX), ("Extension fruit spread", "qss_k15_disp_lw" + SFX),
                      ("Censored likelihood", "qss_k15_tobit_lw" + SFX)]:
        f = OUT / f"lolo_{tag}_points.csv"
        if require(f):
            e = load_points(tag)
            exts[name] = e[e["Model"] == PARENT].copy()
    all_rows, extra, metric_rows = [], {}, []
    for kind in ["Warm", "Cold"]:
        col = f"{kind} pred"
        w_ = kind == "Warm"
        frames = {"Gwanpua v2 (parent)": mech, "Gwanpua original warm prior / median cold": by["Mechanistic"],
                  "Template": tmpl, "Naive": naive,
                  **{m: by[m] for m in sorted(mc_all["Model"].unique())}, **exts}
        if w_:
            cvp = OUT / f"lolo_cvprior_{TAG}_points.csv"
            if require(cvp):          # critique fix (2026-12-04): fair, CV-tuned warm baselines
                d = pd.read_csv(cvp)
                for m in ["Template (CV prior strength)", "Mean curve h=2 d (CV prior strength)"]:
                    if m in set(d["Model"]):
                        frames[m] = d[d["Model"] == m].copy()
            for m in ["Mechanistic v2 [prior SD x0.5]", "Mechanistic v2 [prior SD x2]",
                      "Template [prior SD x0.5]", "Template [prior SD x2]"]:
                frames[m + " [sensitivity]"] = by[m]
        frames[f"Template + {int(BLEND_W * 100)}% Gwanpua blend"] = fixed_blend(mech, tmpl, kind)
        frames[f"Control: template + {int(BLEND_W * 100)}% naive blend"] = fixed_blend(naive, tmpl, kind)
        st, wts = stack(mech, tmpl, kind)
        frames["Blend, LOLO-chosen weight (second-order leak) [sensitivity]"] = st
        frames["Gwanpua + bias recalibration"] = recalibrate(mech, kind, "bias")
        frames["Gwanpua + linear recalibration"] = recalibrate(mech, kind, "linear")
        kr, ch = krr(mech, kind)
        frames["Gwanpua + residual KRR"] = kr
        krs, _ = krr(mech, kind, shuffle=True)
        frames["Control: KRR lab-block shuffled"] = krs
        pcol = {k: ("pred" if "pred" in v.columns else col) for k, v in frames.items()}
        # Critique fix (2026-12-04): derived predictions (blends, recalibration, KRR) inherited the parent's
        # or Naive's CRPS/PIT columns; they have no predictive distribution of their own, so blank them.
        for k in frames:
            if pcol[k] == "pred":
                frames[k] = frames[k].drop(columns=["Cold CRPS", "Cold PIT"], errors="ignore")
        sc = {k: lab_scores(v, pcol[k], w_) for k, v in frames.items()}
        boundary = {lab: bool(v[0] in (KRR_LS[0], KRR_LS[-1]) or v[1] in (KRR_LAM[0], KRR_LAM[-1]))
                    for lab, v in ch.items()}
        extra[kind] = {"nested_blend_weights_on_gwanpua": wts, "krr_choices": {k: list(v) for k, v in ch.items()},
                       "krr_boundary_hits": f"{sum(boundary.values())}/{len(boundary)}"}
        table = pd.DataFrame(sc)
        table.round(3).to_csv(OUT / f"stage4{SFX}_{kind.lower()}_per_lab.csv")
        print(f"\n{kind} start: per-lab log-RMSE\n", table.round(3).to_string())
        print(table.mean().round(3).to_string())
        # Secondary metrics (fixes 16 and 20); descriptive, not used for decisions.
        start = 2 if w_ else 0
        for k, v in frames.items():
            if "[sensitivity]" in k and "Mean curve" not in k:
                continue
            r = {"Task": kind, "Model": k, "Primary (per-lab, series RMSE)": sc[k].mean(),
                 "Points pooled per lab": lab_scores(v, pcol[k], w_, how="points").mean(),
                 "Series-weighted": series_weighted(v, pcol[k], w_)}
            for c in (0.01, 0.03, 0.3, 1.0):
                r[f"c = {c:g}"] = lab_scores(v, pcol[k], w_, c=c).mean()
            if w_ and "Warm3 pred" in v.columns and pcol[k] == col:
                r["Warm k=3 (score points 4+)"] = lab_scores(v, "Warm3 pred", start=3).mean()
            if not w_ and "Cold CRPS" in v.columns and v["Cold CRPS"].notna().any():
                r["Cold CRPS (log)"] = lab_mean_metric(v, "Cold CRPS").mean()
                pit = v["Cold PIT"].dropna()
                r["50% coverage"] = float(((pit >= 0.25) & (pit <= 0.75)).mean())
                r["90% coverage"] = float(((pit >= 0.05) & (pit <= 0.95)).mean())
            metric_rows.append(r)
        ns = n_scored(mech, col, start)
        extra[kind]["labs_with_fewer_than_3_scored_points"] = {k: int(v) for k, v in ns[ns < 3].items()}
        parent = sc["Gwanpua v2 (parent)"]
        blend = f"Template + {int(BLEND_W * 100)}% Gwanpua blend"
        controls = {blend: sc[f"Control: template + {int(BLEND_W * 100)}% naive blend"],
                    "Gwanpua + residual KRR": sc["Control: KRR lab-block shuffled"]}
        # Critique fix (2026-12-04): every addition that was run vs the parent is in the Holm family.
        additions = [a for a in ["Extension ripe", "Extension tail", "Variant Ea free", "Extension basal",
                                 "Extension lag", "Extension fruit spread", "Censored likelihood", blend,
                                 "Gwanpua + residual KRR"] if a in sc]
        rows = [decide(parent, sc[a], f"{kind}: {a} vs Gwanpua v2", control=controls.get(a)) for a in additions]
        family = list(range(len(rows)))                      # Holm family: the additions vs the parent
        # Critique fix (2026-12-05, reviewer A): the blend is 75 % template, so it must also beat the template
        # it is built on; a pass against Gwanpua alone mostly measures the template.
        rows.append(decide(sc["Template"], sc[blend], f"{kind}: {blend} vs its own template (fix A4)",
                           control=controls[blend]))
        rows.append(decide(sc["Gwanpua + linear recalibration"], sc["Gwanpua + residual KRR"],
                           f"{kind}: residual KRR vs linear recalibration (fix 25)"))
        rows.append(decide(sc["Gwanpua original warm prior / median cold"], parent,
                           f"{kind}: Gwanpua v2 vs original Gwanpua (fixes 15/16, descriptive)"))
        # Fix 14: one PRIMARY comparison per task against the best baseline (warm: template; cold: mean curve
        # h = 2 d). Candidate = lowest-error model among Gwanpua v2 and its additions (post hoc).
        # Critique fix (2026-12-04): the warm comparator is the template with CV-chosen prior strength (fairer).
        best_base = "Template (CV prior strength)" if (w_ and "Template (CV prior strength)" in sc) else (
            "Template" if w_ else min([k for k in COLD_BARS if k in sc], key=lambda k: sc[k].mean()))
        # Fix 2026-12-06 (code audit items 2-4): leaky methods (KRR: second-order leak) and temperature-dependent
        # variants in a set with single-temperature folds cannot be the PRIMARY candidate; the candidate's own
        # control (if any) is passed, so the PRIMARY verdict is no longer False by construction.
        st_folds = single_temperature_folds()
        cands = ["Gwanpua v2 (parent)"] + [a for a in additions if not any(x in a for x in LEAKY)
                                           and not (st_folds and any(x in a for x in TEMP_DEPENDENT))]
        best = min(cands, key=lambda k: sc[k].mean())
        rows.append(decide(sc[best_base], sc[best], f"{kind} PRIMARY: {best} vs {best_base} (candidate chosen post hoc)",
                           control=controls.get(best)))
        for b in ["Naive", "Template", "Mean curve (h=2 d)", "Template (CV prior strength)",
                  "Mean curve h=2 d (CV prior strength)"]:
            if b in sc:
                rows.append(decide(sc[b], parent, f"{kind}: Gwanpua v2 vs {b}"))
        all_rows += finalise(rows, family)
    dec = pd.DataFrame(all_rows).drop(columns=["_core", "_effect", "_t_lo"])
    # Critique fix (2026-12-05, reviewer A): KRR trains on other labs' out-of-fold predictions, each made by a
    # fold fit that included the held-out lab (second-order leak, documented above). Until nested folds are
    # run, any KRR verdict is provisional.
    dec = add_caveats(dec)
    dec.insert(1, "Development set", F.DEV_SET_ID)
    dec.to_csv(OUT / f"stage4{SFX}_decisions.csv", index=False)
    met = pd.DataFrame(metric_rows)
    met.round(3).to_csv(OUT / f"stage4{SFX}_secondary_metrics.csv", index=False)
    # Peak metrics (cold), from the per-series score tables.
    sc_rows = pd.read_csv(OUT / f"lolo_{TAG}_predictions_scores.csv")
    sc_rows = pd.concat([sc_rows, pd.read_csv(OUT / f"lolo_meancurve{SFX}_scores.csv")], ignore_index=True)
    pk = sc_rows.dropna(subset=["Peak-day error (t25 d)"])
    pk = pk[pk["Obs peak interior"].astype(bool)]
    peak = pk.assign(abs_err=pk["Peak-day error (t25 d)"].abs()).groupby(["Model", "Held-out lab"])[
        ["abs_err", "Log peak ratio"]].mean().groupby("Model").mean().round(3)
    peak.columns = ["Mean |peak-day error| (t25 d)", "Mean log peak ratio"]
    peak.to_csv(OUT / f"stage4{SFX}_peak_metrics.csv")
    (OUT / f"stage4{SFX}_details.json").write_text(json.dumps(extra, indent=1, default=str))
    pd.set_option("display.width", 300)
    print("\n", dec.to_string(index=False))
    print("\n", met.round(3).to_string(index=False))
    print("\n", peak.to_string())


if __name__ == "__main__":
    main()
