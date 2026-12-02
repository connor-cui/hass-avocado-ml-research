"""Analysis of the exhaustive ML benchmark (raw_results.json written by ml_benchmark.run).

Rules (research_notes/Exhaustive ML benchmark Hass/benchmarking_rules.md):
  * The honest headline is a *procedure*: inside each outer fold choose the configuration (or the mechanism alone)
    with the best inner leave-one-group-out score, then score it on the untouched outer group.
  * Per-configuration outer scores form a leaderboard that is biased by selection (winner's curse); the gap
    between its best entry and the nested procedure is reported.
  * "Where ML plugs in" and "how much it matters" are measured by refit ablation: the same nested selection
    restricted to one placement / family / synthetic arm / feature set (nothing is re-tuned on outer data).
  * Inference uses the groups as units: exact paired sign-flip test (2^n relabelings), Bayesian correlated
    t-test with rho = 1/n_groups and a region of practical equivalence (ROPE = 10 % of the mechanism MAE).
    Confirmatory comparisons are pre-declared (two per dataset, Holm); everything else is descriptive.
"""

from __future__ import annotations

import itertools
import math
from collections import Counter, defaultdict

import numpy as np
from scipy import stats

from .common import read_json, write_json, write_rows

CONFIRMATORY = ("select_all", "select_conservative", "ensemble_top5")


def _fold_mae(pred, obs):
    p, o = np.asarray(pred, float), np.asarray(obs, float)
    return float(np.mean(np.abs(p - o)))


def sign_flip(diffs):
    d = np.asarray(diffs, float)
    observed = abs(d.mean())
    count = 0
    total = 0
    for signs in itertools.product((1, -1), repeat=len(d)):
        total += 1
        count += abs((d * signs).mean()) >= observed - 1e-12
    return count / total


def bayes_correlated_t(diffs, rope):
    """Posterior for the mean improvement (positive = ML better), Benavoli et al. 2017."""
    d = np.asarray(diffs, float)
    n = len(d)
    rho = 1.0 / n
    sd = d.std(ddof=1)
    if sd == 0:
        m = d.mean()
        return dict(p_better=float(m > rope), p_rope=float(abs(m) <= rope), p_worse=float(m < -rope))
    scale = math.sqrt((1 / n + rho / (1 - rho)) * sd ** 2)
    dist = stats.t(df=n - 1, loc=d.mean(), scale=scale)
    return dict(p_better=float(1 - dist.cdf(rope)), p_rope=float(dist.cdf(rope) - dist.cdf(-rope)),
                p_worse=float(dist.cdf(-rope)))


def _holm(pvalues):
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted = [0.0] * len(pvalues)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def analyze(out_dir):
    raw = read_json(out_dir / "raw_results.json")
    bases = {(b["dataset"], b["held"]): b for b in raw["bases"]}
    by_fold = defaultdict(list)
    for r in raw["results"]:
        if r["inner_score"] is None or any(p is None for p in r["predictions"]):
            continue
        by_fold[(r["dataset"], r["held"])].append(r)
    summary = {}
    for dataset in sorted({k[0] for k in bases}):
        summary[dataset] = _analyze_dataset(out_dir, dataset, {k[1]: v for k, v in bases.items() if k[0] == dataset},
                                            {k[1]: v for k, v in by_fold.items() if k[0] == dataset})
    write_json(out_dir / "summary.json", summary)
    try:
        _figures(out_dir, summary)
    except Exception as error:  # noqa: BLE001 - figures are optional; the tables are the record
        summary["figure_error"] = repr(error)
    return {d: {k: summary[d][k] for k in ("headline", "confirmatory", "winners_curse")} for d in summary
            if isinstance(summary[d], dict) and "headline" in summary[d]}


def _key(r):
    return (r["model"], r["mode"], r["features"], r["synthetic"])


def _analyze_dataset(out_dir, dataset, bases, folds):
    held_list = sorted(bases)
    obs = {h: bases[h]["observed"] for h in held_list}
    mech_mae = {h: _fold_mae(bases[h]["mechanism"], obs[h]) for h in held_list}
    mean_mae = {h: _fold_mae(bases[h]["train_mean_curve"], obs[h]) for h in held_list}
    ref = float(np.mean(list(mech_mae.values())))
    rope = 0.10 * ref

    # ---------------- leaderboard (descriptive, biased by selection)
    table = defaultdict(dict)
    for h in held_list:
        for r in folds.get(h, []):
            table[_key(r)][h] = r
    complete = {k: v for k, v in table.items() if len(v) == len(held_list)}
    leaderboard = []
    for k, per in complete.items():
        maes = [_fold_mae(per[h]["predictions"], obs[h]) for h in held_list]
        diffs = [mech_mae[h] - m for h, m in zip(held_list, maes)]
        leaderboard.append(dict(dataset=dataset, model=k[0], mode=k[1], features=k[2], synthetic=k[3],
                                outer_equal_group_mae=float(np.mean(maes)),
                                ratio_to_mechanism=float(np.mean(maes)) / ref,
                                groups_better_than_mechanism=int(sum(d > 0 for d in diffs)),
                                mean_inner_score=float(np.mean([per[h]["inner_score"] for h in held_list])),
                                **{f"mae_{h}": m for h, m in zip(held_list, maes)},
                                note="descriptive only: chosen after seeing outer scores (winner's curse)"))
    leaderboard.sort(key=lambda r: r["outer_equal_group_mae"])
    write_rows(out_dir / f"{dataset}_leaderboard.csv", leaderboard)

    # ---------------- honest nested procedures
    def select(filter_fn, include_mechanism=True, margin=0.0):
        maes, chosen, shares = [], [], []
        for h in held_list:
            cands = [r for r in folds.get(h, []) if filter_fn(r)]
            options = [(r["inner_score"], 1, r) for r in cands]
            if include_mechanism:  # margin > 0: ML must beat the mechanism's inner score by that fraction
                options.append((bases[h]["mechanism_inner_score"] * (1 - margin), 0, None))
            options.sort(key=lambda t: (t[0], t[1]))
            best = options[0][2]
            pred = bases[h]["mechanism"] if best is None else best["predictions"]
            chosen.append("mechanism" if best is None else "|".join(_key(best)))
            maes.append(_fold_mae(pred, obs[h]))
            shares.append(_share(pred, bases[h]["mechanism"]))
        return maes, chosen, shares

    def ensemble(k, filter_fn=lambda r: True):
        maes, shares = [], []
        for h in held_list:
            cands = sorted((r for r in folds.get(h, []) if filter_fn(r)), key=lambda r: r["inner_score"])[:k]
            pred = np.mean([c["predictions"] for c in cands], axis=0)
            maes.append(_fold_mae(pred, obs[h]))
            shares.append(_share(pred, bases[h]["mechanism"]))
        return maes, shares

    procedures = {}
    procedures["mechanism_only"] = (list(mech_mae.values()), ["mechanism"] * len(held_list), [0.0] * len(held_list))
    procedures["training_mean_curve"] = (list(mean_mae.values()), ["mean curve"] * len(held_list), [None] * len(held_list))
    procedures["select_all"] = select(lambda r: True)
    procedures["select_conservative"] = select(lambda r: True, margin=0.10)
    procedures["select_all_ml_forced"] = select(lambda r: True, include_mechanism=False)
    for mode in sorted({r["mode"] for v in folds.values() for r in v}):
        procedures[f"mode={mode}"] = select(lambda r, m=mode: r["mode"] == m, include_mechanism=False)
    for model in sorted({r["model"] for v in folds.values() for r in v}):
        procedures[f"family={model}"] = select(lambda r, m=model: r["model"] == m, include_mechanism=False)
    for synth in ("none", "gaussian", "mechanistic"):
        procedures[f"synthetic={synth}"] = select(lambda r, s=synth: r["synthetic"] == s and r["features"] == "base",
                                                  include_mechanism=False)
    for fs in sorted({r["features"] for v in folds.values() for r in v}):
        procedures[f"features={fs}"] = select(lambda r, f=fs: r["features"] == f and r["synthetic"] == "none",
                                              include_mechanism=False)
    procedures["uses_mechanism"] = select(lambda r: not r["mode"].startswith("pure"), include_mechanism=False)
    procedures["no_mechanism_pure_ml"] = select(lambda r: r["mode"].startswith("pure"), include_mechanism=False)
    ensemble_curve = []
    for k in (1, 2, 3, 5, 10, 25, 50, 100):
        maes, shares = ensemble(k)
        ensemble_curve.append(dict(dataset=dataset, k=k, equal_group_mae=float(np.mean(maes))))
        procedures[f"ensemble_top{k}"] = (maes, [f"top-{k} by inner score"] * len(held_list), shares)
    for mode in ("residual", "log_residual", "feature_log"):
        maes, shares = ensemble(5, lambda r, m=mode: r["mode"] == m)
        procedures[f"ensemble_top5_{mode}"] = (maes, [f"top-5 {mode}"] * len(held_list), shares)
    write_rows(out_dir / f"{dataset}_ensemble_size.csv", ensemble_curve)

    rows = []
    for name, (maes, chosen, shares) in procedures.items():
        diffs = [mech_mae[h] - m for h, m in zip(held_list, maes)]
        rows.append(dict(dataset=dataset, procedure=name, equal_group_mae=float(np.mean(maes)),
                         ratio_to_mechanism=float(np.mean(maes)) / ref,
                         mean_improvement=float(np.mean(diffs)),
                         groups_better=int(sum(d > 0 for d in diffs)), groups=len(diffs),
                         sign_flip_p_two_sided=sign_flip(diffs) if name != "mechanism_only" else 1.0,
                         **{f"bayes_{k}": v for k, v in (bayes_correlated_t(diffs, rope)
                                                         if name != "mechanism_only" else {}).items()},
                         median_correction_share=(float(np.median([s for s in shares if s is not None]))
                                                if any(s is not None for s in shares) else None),
                         selected=";".join(f"{c}x{n}" for c, n in Counter(chosen).most_common(4)),
                         **{f"mae_{h}": m for h, m in zip(held_list, maes)}))
    rows.sort(key=lambda r: r["equal_group_mae"])
    write_rows(out_dir / f"{dataset}_honest_procedures.csv", rows)
    by_name = {r["procedure"]: r for r in rows}
    p = [by_name[c]["sign_flip_p_two_sided"] for c in CONFIRMATORY]
    confirmatory = [dict(procedure=c, mae=by_name[c]["equal_group_mae"], mechanism=ref,
                         improvement=by_name[c]["mean_improvement"], groups_better=by_name[c]["groups_better"],
                         p=pp, p_holm=ph, bayes_p_better=by_name[c].get("bayes_p_better"),
                         bayes_p_rope=by_name[c].get("bayes_p_rope"))
                    for c, pp, ph in zip(CONFIRMATORY, p, _holm(p))]
    # placement x family matrix (best descriptive outer MAE over features/synthetic arms), ratio to mechanism
    matrix = defaultdict(dict)
    for r in leaderboard:
        cur = matrix[r["model"]].get(r["mode"])
        if cur is None or r["ratio_to_mechanism"] < cur:
            matrix[r["model"]][r["mode"]] = r["ratio_to_mechanism"]
    write_rows(out_dir / f"{dataset}_family_by_placement_ratio.csv",
               [dict(model=m, **v) for m, v in sorted(matrix.items())])
    best = leaderboard[0] if leaderboard else None
    curves = {}
    for h in held_list:
        cands = sorted(folds.get(h, []), key=lambda r: r["inner_score"])
        options = [(c["inner_score"], 1, c) for c in cands[:1]] + [(bases[h]["mechanism_inner_score"], 0, None)]
        pick = min(options, key=lambda t: (t[0], t[1]))[2]
        curves[h] = dict(days=bases[h]["days"], observed=obs[h], mechanism=bases[h]["mechanism"],
                         honest=bases[h]["mechanism"] if pick is None else pick["predictions"],
                         top5=np.mean([c["predictions"] for c in cands[:5]], axis=0).tolist())
    hyper = Counter((r["model"], r["hyper_index"]) for v in folds.values() for r in v)
    return dict(
        n_groups=len(held_list), groups=held_list, n_configurations=len(complete),
        n_fits_scored=sum(len(v) for v in folds.values()), rope=rope, mechanism_mae=ref,
        headline=dict(mechanism=ref, mean_curve=float(np.mean(list(mean_mae.values()))),
                      honest_select_all=by_name["select_all"]["equal_group_mae"],
                      honest_selected=by_name["select_all"]["selected"],
                      ensemble_top5=by_name["ensemble_top5"]["equal_group_mae"],
                      best_leaderboard=best and best["outer_equal_group_mae"],
                      best_leaderboard_config=best and "|".join((best["model"], best["mode"], best["features"],
                                                                 best["synthetic"]))),
        winners_curse=dict(best_leaderboard=best and best["outer_equal_group_mae"],
                           honest=by_name["select_all"]["equal_group_mae"],
                           optimism=best and by_name["select_all"]["equal_group_mae"] - best["outer_equal_group_mae"]),
        confirmatory=confirmatory, procedures=rows, matrix=matrix, ensemble_curve=ensemble_curve,
        hyper_index_counts={f"{m}#{i}": n for (m, i), n in sorted(hyper.items())},
        mechanism_parameters={h: bases[h]["mechanism_parameters"] for h in held_list},
        scales={h: bases[h]["scale"] for h in held_list}, curves=curves)


def _share(pred, mech):
    p, m = np.asarray(pred, float), np.asarray(mech, float)
    denom = np.sum(np.abs(p)) + 1e-12
    return float(np.sum(np.abs(p - m)) / denom)


def _figures(out_dir, summary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    modes = ["pure_raw", "pure_log", "feature_raw", "feature_log", "residual", "log_residual"]
    datasets = [d for d in summary if isinstance(summary[d], dict) and "matrix" in summary[d]]
    fig, axes = plt.subplots(1, len(datasets), figsize=(6.5 * len(datasets), 8), squeeze=False)
    for ax, d in zip(axes[0], datasets):
        mat = summary[d]["matrix"]
        models = sorted(mat)
        grid = np.array([[mat[m].get(mo, np.nan) for mo in modes] for m in models])
        im = ax.imshow(np.log2(grid), cmap="RdBu_r", vmin=-1.5, vmax=1.5, aspect="auto")
        ax.set_xticks(range(len(modes)), modes, rotation=40, ha="right")
        ax.set_yticks(range(len(models)), models, fontsize=8)
        for i, j in itertools.product(range(len(models)), range(len(modes))):
            if np.isfinite(grid[i, j]):
                ax.text(j, i, f"{grid[i, j]:.2f}", ha="center", va="center", fontsize=6.5)
        ax.set_title(f"{d}: best outer MAE / mechanism MAE\n(descriptive leaderboard, <1 = better)")
    fig.colorbar(im, ax=axes[0].tolist(), shrink=0.6, label="log2 ratio")
    fig.savefig(out_dir / "fig_family_by_placement.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, len(datasets), figsize=(7 * len(datasets), 7), squeeze=False)
    for ax, d in zip(axes[0], datasets):
        rows = [r for r in summary[d]["procedures"] if not r["procedure"].startswith("family=")]
        rows = sorted(rows, key=lambda r: r["equal_group_mae"])
        names = [r["procedure"] for r in rows]
        ax.barh(range(len(rows)), [r["equal_group_mae"] for r in rows],
                color=["#888" if n == "mechanism_only" else "#3b7dd8" for n in names])
        for i, r in enumerate(rows):
            vals = [v for k, v in r.items() if k.startswith("mae_")]
            ax.scatter(vals, [i] * len(vals), s=6, color="k", alpha=0.5)
        ax.axvline(summary[d]["mechanism_mae"], color="#c33", lw=1, ls="--", label="mechanism alone")
        ax.set_yticks(range(len(rows)), names, fontsize=7)
        ax.invert_yaxis()
        ax.set_xlabel("held-out equal-group MAE (dots: individual groups)")
        ax.set_title(f"{d}: honest nested procedures")
        ax.legend(loc="lower right")
    fig.savefig(out_dir / "fig_honest_procedures.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    for d in datasets:
        curves = summary[d]["curves"]
        n = len(curves)
        cols = 3
        fig, axes = plt.subplots(math.ceil(n / cols), cols, figsize=(12, 3.2 * math.ceil(n / cols)), squeeze=False)
        for ax, (h, c) in zip(axes.flat, curves.items()):
            ax.plot(c["days"], c["observed"], "ko", ms=4, label="measured (held out)")
            ax.plot(c["days"], c["mechanism"], "-", color="#c33", label="mechanism (fold-fitted)")
            ax.plot(c["days"], c["honest"], "-", color="#3b7dd8", label="honest selected ML")
            ax.plot(c["days"], c["top5"], "--", color="#2a9d5c", label="top-5 ensemble")
            ax.set_title(str(h), fontsize=9)
        for ax in list(axes.flat)[n:]:
            ax.axis("off")
        axes.flat[0].legend(fontsize=7)
        unit = "nmol/kg/s" if d == "G55" else "uL/kg/h"
        fig.supylabel(f"ethylene ({unit})")
        fig.supxlabel("day" if d == "G55" else "day at 20 C after storage")
        fig.savefig(out_dir / f"fig_{d}_heldout_curves.png", dpi=140, bbox_inches="tight")
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    for d in datasets:
        curve = summary[d]["ensemble_curve"]
        ax.plot([c["k"] for c in curve], [c["equal_group_mae"] / summary[d]["mechanism_mae"] for c in curve], "o-", label=d)
    ax.axhline(1, color="#c33", ls="--", lw=1, label="mechanism alone")
    ax.set_xscale("log")
    ax.set_xlabel("ensemble size (top-k configurations by inner score)")
    ax.set_ylabel("held-out MAE / mechanism MAE")
    ax.legend()
    fig.savefig(out_dir / "fig_ensemble_size.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
