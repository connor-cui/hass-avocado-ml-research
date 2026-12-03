"""Stage 4: verified machine-learning additions and model comparison on leave-one-lab-out predictions.

Works only from the saved out-of-lab predictions (`lolo_<tag>_points.csv`), so no addition ever
sees the held-out lab. Task scored: warm start (first 2 points of each series known; score points 3+)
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
C = 0.1
RNG = np.random.default_rng(2026)


def load_points(tag):
    p = pd.read_csv(OUT / f"lolo_{tag}_points.csv")
    return p


def lab_scores(df, col, warm=True):
    """Per-lab mean of per-series log-RMSE for prediction column `col`."""
    d = df[df["Index"] >= 2] if warm else df
    d = d.dropna(subset=[col])
    s = (d.assign(e=(np.log(d["y"] + C) - np.log(d[col].clip(lower=0) + C)) ** 2)
         .groupby(["Held-out lab", "Series"])["e"].mean().pow(0.5))
    return s.groupby("Held-out lab").mean()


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
    grid = [(ls, lam) for ls in (0.5, 1.0, 2.0) for lam in (1.0, 3.0, 10.0, 30.0)]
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
    Holm-adjusted within each task's family of additions (filled in by `finalise`)."""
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
    core = (diff.mean() >= margin) and (n_better >= 6) and (worst > -3 * margin) and (beats_control is not False)
    return {"Comparison": name, "Parent mean": round(p.mean(), 3), "Child mean": round(c.mean(), 3),
            "Mean improvement": round(diff.mean(), 3), "Required (10%)": round(margin, 3),
            "Bootstrap 95% CI": f"{lo:.3f} to {hi:.3f}",
            "t7 95% CI": f"{diff.mean() - half:.3f} to {diff.mean() + half:.3f}",
            "Sign-flip p": round(sign_flip_p(diff), 4), "Holm p": np.nan,
            "Labs improved": f"{n_better}/{n}", "Worst lab change": round(worst, 3),
            "Control mean": None if control is None else round(control[labs].mean(), 3),
            "Beats control": "n/a" if beats_control is None else beats_control,
            "Test-A direction": "pending",
            "Works (old rule, dev only)": bool(core and lo > 0),
            "_core": bool(core), "_t_lo": diff.mean() - half}


def finalise(rows, family):
    """Holm-adjust the sign-flip p-values within `family` (list of row indices) and set the repaired verdict."""
    adj = holm({i: rows[i]["Sign-flip p"] for i in family})
    for i, r in enumerate(rows):
        if i in adj:
            r["Holm p"] = round(adj[i], 4)
        p_used = r["Holm p"] if i in adj else r["Sign-flip p"]
        r["Works (repaired rule, dev only)"] = bool(r["_core"] and r["_t_lo"] > 0 and p_used < 0.05)
    return rows


def main():
    base = load_points("qss_k15")
    mech = base[base["Model"] == "Mechanistic"].copy()
    tmpl = base[base["Model"] == "Template (shift+scale)"].copy()
    naive = base[base["Model"] == "Naive"].copy()
    mc_all = pd.read_csv(OUT / "lolo_meancurve_points.csv")
    all_rows, extra = [], {}
    for kind in ["Warm", "Cold"]:
        col = f"{kind} pred"
        w_ = kind == "Warm"
        sc = {"Gwanpua (current)": lab_scores(mech, col, w_),
              "Template": lab_scores(tmpl, col, w_),
              "Naive": lab_scores(naive, col, w_)}
        for m in sorted(mc_all["Model"].unique()):
            sc[m] = lab_scores(mc_all[mc_all["Model"] == m], col, w_)
        for ext in ["qss_k15_ripe", "qss_k15_tail"]:
            f = OUT / f"lolo_{ext}_points.csv"
            if f.exists():
                e = load_points(ext)
                sc[f"Extension {ext.split('_')[-1]}"] = lab_scores(e[e["Model"] == "Mechanistic"], col, w_)
        st, w = stack(mech, tmpl, kind)
        sc["Gwanpua + stacking"] = lab_scores(st, "pred", w_)
        # Bug fix 4: control for stacking = the same blending procedure with an uninformative partner.
        stn, _ = stack(mech, naive, kind)
        sc["Control: stacking with naive"] = lab_scores(stn, "pred", w_)
        kr, ch = krr(mech, kind)
        sc["Gwanpua + residual KRR"] = lab_scores(kr, "pred", w_)
        krs, _ = krr(mech, kind, shuffle=True)
        sc["Control: KRR lab-block shuffled"] = lab_scores(krs, "pred", w_)
        extra[kind] = {"stack_weights_on_mechanistic": w, "krr_choices": {k: list(v) for k, v in ch.items()}}
        table = pd.DataFrame(sc)
        table.round(3).to_csv(OUT / f"stage4_{kind.lower()}_per_lab.csv")
        print(f"\n{kind} start: per-lab log-RMSE\n", table.round(3).to_string())
        print(table.mean().round(3).to_string())
        parent = sc["Gwanpua (current)"]
        controls = {"Gwanpua + stacking": sc["Control: stacking with naive"],
                    "Gwanpua + residual KRR": sc["Control: KRR lab-block shuffled"]}
        additions = ["Extension ripe", "Extension tail", "Gwanpua + stacking", "Gwanpua + residual KRR"]
        additions = [a for a in additions if a in sc]
        rows = [decide(parent, sc[a], f"{kind}: {a} vs Gwanpua (current)", control=controls.get(a))
                for a in additions]
        family = list(range(len(rows)))                      # Holm family: the additions vs the parent
        # Fix 14: one PRIMARY comparison per task, against the best baseline for that task
        # (warm: template; cold: mean curve h = 2 d). The candidate is the lowest-error model among the
        # current Gwanpua model and its additions (selected on these dev folds, so labelled post hoc).
        best_base = "Template" if kind == "Warm" else "Mean curve (h=2 d)"
        cands = ["Gwanpua (current)"] + additions
        best = min(cands, key=lambda k: sc[k].mean())
        rows.append(decide(sc[best_base], sc[best], f"{kind} PRIMARY: {best} vs {best_base} (candidate chosen post hoc)"))
        for b in ["Naive", "Template", "Mean curve (h=2 d)"]:
            rows.append(decide(sc[b], parent, f"{kind}: Gwanpua (current) vs {b}"))
        all_rows += finalise(rows, family)
    dec = pd.DataFrame(all_rows).drop(columns=["_core", "_t_lo"])
    dec.to_csv(OUT / "stage4_decisions.csv", index=False)
    (OUT / "stage4_details.json").write_text(json.dumps(extra, indent=1, default=str))
    pd.set_option("display.width", 300)
    print("\n", dec.to_string(index=False))


if __name__ == "__main__":
    main()
