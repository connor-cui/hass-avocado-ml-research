"""Summaries and figures from results/*.csv (no fitting).  python analyze.py"""
from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import common as C
import emulator

R = C.HERE / "results"
FIG = C.HERE / "figures"
ORDER = ["single", "pooled", "hierarchical", "gp", "persistence", "single_lsq"]
NAMES = {"single": "One series only (Bayes)", "pooled": "All WT, complete pooling",
         "hierarchical": "All WT, partial pooling", "gp": "Gaussian process (pure ML)",
         "persistence": "Persistence (naive)", "single_lsq": "One series, existing least squares",
         "hierarchical+ustun": "Partial pooling + 5 Ustun cultivars"}
COLORS = {"single": "#7a5195", "pooled": "#ef5675", "hierarchical": "#003f5c", "gp": "#ffa600",
          "persistence": "#999999", "single_lsq": "#bc5090"}


def per_series(points, keys=("model", "k")):
    g = points.groupby(list(keys) + ["series"], dropna=False)
    out = g.agg(log_mae=("abs_log_error", "mean"), mae=("abs_error_uL_kg_h", "mean"),
                coverage80=("covered80", lambda s: np.nan if s.isna().all() else s.astype(float).mean()),
                interval_score=("interval_score", "mean"), n_points=("abs_log_error", "size"),
                seconds=("seconds", "max") if "seconds" in points else ("abs_log_error", "size")).reset_index()
    return out


def macro(ps, keys=("model", "k")):
    return ps.groupby(list(keys), dropna=False).agg(
        log_mae=("log_mae", "mean"), mae=("mae", "mean"), coverage80=("coverage80", "mean"),
        interval_score=("interval_score", "mean"), series=("series", "nunique"),
        points=("n_points", "sum")).reset_index()


def paired(ps, a, b, k, keys_extra=None):
    x = ps[(ps.model == a) & (ps.k == k)].set_index("series").log_mae
    y = ps[(ps.model == b) & (ps.k == k)].set_index("series").log_mae
    d = (x - y).dropna()
    margin = C.PROTOCOL["validation"]["practical_margin_log_units"]
    return dict(comparison=f"{a} - {b}", k=k, n_series=int(len(d)), mean_difference=float(d.mean()),
                per_series={s: round(float(v), 4) for s, v in d.items()},
                better_count=int((d < 0).sum()), worse_count=int((d > 0).sum()),
                better_by_margin=int((d < -margin).sum()), worse_by_margin=int((d > margin).sum()),
                min_one_sided_sign_p=float(0.5 ** len(d)) if len(d) else np.nan)


def fmt_table(df, cols, floatfmt=3):
    head = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    body = ""
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            cells.append(f"{v:.{floatfmt}f}" if isinstance(v, (float, np.floating)) and np.isfinite(v)
                         else ("—" if isinstance(v, (float, np.floating)) else str(v)))
        body += "| " + " | ".join(cells) + " |\n"
    return head + body


def fig_emulator():
    net = emulator.load()
    x, y = emulator.simulate_design(400, 777, workers=4)
    ok = np.isfinite(y).all(1)
    x, y = x[ok], y[ok]
    pred = net.predict(x)
    peak = np.exp(y.max(1)) - C.OFFSET
    rel = (peak <= 60) & (peak >= 1)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    rng = np.random.default_rng(3)
    for j, i in enumerate(rng.choice(np.flatnonzero(rel), 5, replace=False)):
        c = plt.cm.viridis(j / 5)
        ax[0].plot(C.GRID_DAYS, np.exp(y[i]) - C.OFFSET, color=c, lw=2, alpha=0.6)
        ax[0].plot(C.GRID_DAYS, np.exp(pred[i]) - C.OFFSET, color=c, lw=1, ls="--")
    ax[0].set(xlabel="Days from first reading", ylabel="Ethylene (µL/kg/h)",
              title="Exact ODE (solid) vs emulator (dashed)")
    err = (pred - y)[rel].ravel()
    ax[1].hist(err, bins=80, color="#003f5c")
    ax[1].set(xlabel="Emulator error, log(y + 0.1)", ylabel="Grid points",
              title=f"Fresh test runs, peak 1–60 µL/kg/h (RMSE {np.sqrt(np.mean(err ** 2)):.3f})")
    fig.tight_layout()
    fig.savefig(FIG / "fig1_emulator.png", dpi=160)
    plt.close(fig)
    return float(np.sqrt(np.mean(err ** 2)))


def fig_forecasts(curves, points, series, k):
    models = ["single", "pooled", "hierarchical"]
    fig, axes = plt.subplots(1, len(series), figsize=(4 * len(series), 3.6))
    for ax, s in zip(axes, series):
        name = C.short(s)
        for mdl in models:
            c = curves[(curves.series == name) & (curves.k == k) & (curves.model == mdl) & (curves.tau_scale == 1.0)]
            if c.empty:
                continue
            ax.plot(c.day, c["median"], color=COLORS[mdl], label=NAMES[mdl])
            if mdl != "pooled":
                ax.fill_between(c.day, c.lo80.clip(lower=0), c.hi80, color=COLORS[mdl], alpha=0.12)
        ax.scatter(s["days"][:k], s["y"][:k], color="k", zorder=5, label="Readings used")
        ax.scatter(s["days"][k:], s["y"][k:], facecolor="white", edgecolor="k", zorder=5, label="Hidden readings")
        ax.set(title=f"{name} ({s['temperature_C']:g} °C)", xlabel="Day")
        ax.set_ylim(0, max(s["y"].max() * 1.8, 1))
    axes[0].set_ylabel("Ethylene (µL/kg/h)")
    axes[-1].legend(fontsize=7, loc="upper right")
    fig.suptitle(f"Forecasting a held-out tomato from its first {k} readings (bands: 80% predictive)", y=1.02)
    fig.tight_layout()
    fig.savefig(FIG / f"fig2_forecasts_k{k}.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def fig_errors(ps):
    ks = sorted(ps.k.dropna().unique())
    fig, axes = plt.subplots(1, len(ks), figsize=(4.2 * len(ks), 3.8), sharey=True)
    for ax, k in zip(axes, ks):
        sub = ps[(ps.k == k) & (ps.tau_scale == 1.0)]
        for j, mdl in enumerate([m for m in ORDER if m in set(sub.model)]):
            v = sub[sub.model == mdl]
            ax.scatter(np.full(len(v), j) + np.linspace(-0.15, 0.15, len(v)), v.log_mae, color=COLORS[mdl], s=22)
            ax.hlines(v.log_mae.mean(), j - 0.3, j + 0.3, color="k")
        labels = [m for m in ORDER if m in set(sub.model)]
        ax.set_xticks(range(len(labels)), [NAMES[m].replace(", ", ",\n").replace(" (", "\n(") for m in labels],
                      rotation=90, fontsize=7)
        ax.set_title(f"k = {int(k)} readings known")
    axes[0].set_ylabel("Held-out log-MAE (dots: series; bar: mean)")
    fig.tight_layout()
    fig.savefig(FIG / "fig3_heldout_errors.png", dpi=160)
    plt.close(fig)


def fig_parameters(par):
    fig, axes = plt.subplots(1, 4, figsize=(14, 3.2))
    series = list(dict.fromkeys(par.series))
    for ax, name in zip(axes, C.Q_NAMES):
        for j, s in enumerate(series):
            for off, mdl in ((-0.12, "single"), (0.12, "hierarchical")):
                r = par[(par.series == s) & (par.model == mdl)]
                if r.empty:
                    continue
                r = r.iloc[0]
                ax.errorbar(r[f"{name}_median"], j + off, xerr=[[r[f"{name}_median"] - r[f"{name}_q05"]],
                            [r[f"{name}_q95"] - r[f"{name}_median"]]], fmt="o", color=COLORS[mdl], ms=4)
        ax.set_yticks(range(len(series)), series)
        ax.set_title(name.replace("_", " "), fontsize=9)
    axes[0].plot([], [], "o", color=COLORS["single"], label="One series only")
    axes[0].plot([], [], "o", color=COLORS["hierarchical"], label="Partial pooling")
    axes[0].legend(fontsize=7)
    fig.suptitle("Posterior medians and 90% intervals, all readings (transformed scale)")
    fig.tight_layout()
    fig.savefig(FIG / "fig4_parameters.png", dpi=160)
    plt.close(fig)


def main():
    FIG.mkdir(exist_ok=True)
    summary, md = {}, []
    series = C.load_series()
    summary["emulator_fresh_rmse_peak_1_60"] = fig_emulator()
    summary["emulator_validation"] = json.loads((emulator.ART / "emulator_validation.json").read_text())

    pts = pd.read_csv(R / "loso_primary_points.csv")
    pts["tau_scale"] = pts.tau_scale.fillna(1.0)
    ps = per_series(pts, keys=("model", "k", "tau_scale"))
    ps.to_csv(R / "loso_primary_by_series.csv", index=False)
    mac = macro(ps, keys=("model", "k", "tau_scale"))
    mac.to_csv(R / "loso_primary_macro.csv", index=False)
    main_ps = ps[ps.tau_scale == 1.0]
    summary["confirmatory"] = [paired(main_ps, "hierarchical", b, k) for b in ("single", "pooled") for k in (2, 3)]
    summary["exploratory"] = [paired(main_ps, "hierarchical", b, k) for b in ("gp", "persistence", "single_lsq")
                              for k in (1, 2, 3) if not main_ps[(main_ps.model == b) & (main_ps.k == k)].empty]
    dl = pd.read_csv(R / "loso_primary_diagnostics.csv")
    dl["tau_scale"] = dl.tau_scale.fillna(1.0)
    dl["converged"] = (dl.rhat_max <= C.PROTOCOL["mcmc"]["rhat_target"]) & (dl.ode_importance_efficiency >= 0.10)
    bad = set(zip(dl[~dl.converged].series, dl[~dl.converged].k, dl[~dl.converged].model, dl[~dl.converged].tau_scale))
    ps["fit_converged"] = [(s_, k_, m_, t_) not in bad for s_, k_, m_, t_ in zip(ps.series, ps.k, ps.model, ps.tau_scale)]
    ps.to_csv(R / "loso_primary_by_series.csv", index=False)
    conv = main_ps.assign(ok=[(s_, k_, m_, 1.0) not in bad for s_, k_, m_ in zip(main_ps.series, main_ps.k, main_ps.model)])
    keep = conv[conv.ok]
    # drop a series from a comparison when either model's fit failed for it
    summary["sensitivity_converged_only"] = []
    for b in ("single", "pooled"):
        for k in (2, 3):
            x = keep[(keep.model == "hierarchical") & (keep.k == k)].set_index("series").log_mae
            y = keep[(keep.model == b) & (keep.k == k)].set_index("series").log_mae
            d = (x - y).dropna()
            summary["sensitivity_converged_only"].append(dict(comparison=f"hierarchical - {b}", k=k, n_series=int(len(d)),
                mean_difference=float(d.mean()) if len(d) else None, per_series={s_: round(float(v), 4) for s_, v in d.items()}))
    md.append("\n### Sensitivity: comparisons using converged fits only\n")
    for r in summary["sensitivity_converged_only"]:
        md.append(f"- {r['comparison']}, k={r['k']}: mean {r['mean_difference']:+.3f} over {r['n_series']} series {r['per_series']}")
    flagged = dl[~dl.converged][["fold", "model", "tau_scale", "rhat_max", "ode_importance_efficiency"]]
    md.append("\n### Non-converged leave-one-series-out fits (kept and flagged, protocol amendment 3)\n")
    md.append(fmt_table(flagged, list(flagged.columns)))
    sens = ps[ps.model == "hierarchical"].pivot_table(index=["series", "k"], columns="tau_scale", values="log_mae")
    summary["tau_sensitivity"] = sens.reset_index().to_dict("records")
    md.append("## Leave-one-series-out forecasting (primary, tau prior 1.0)\n")
    t = mac[mac.tau_scale == 1.0].copy()
    t["order"] = t.model.map({m: i for i, m in enumerate(ORDER)})
    t = t.sort_values(["k", "order"])
    t["model"] = t.model.map(NAMES)
    md.append(fmt_table(t, ["k", "model", "series", "points", "log_mae", "mae", "coverage80", "interval_score"]))
    md.append("\n### Per series log-MAE\n")
    wide = main_ps.pivot_table(index=["k", "model"], columns="series", values="log_mae").reset_index()
    wide["model"] = wide.model.map(NAMES)
    md.append(fmt_table(wide, list(wide.columns)))
    curves = pd.read_csv(R / "loso_primary_curves.csv")
    curves["tau_scale"] = curves.tau_scale.fillna(1.0)
    for k in (1, 2, 3):
        fig_forecasts(curves, pts, series, k)
    fig_errors(ps)

    # read the stage files by name (a glob would also match all_diagnostics.csv from an earlier run)
    stage_files = ["loso_primary_diagnostics.csv", "loro_diagnostics.csv", "full_diagnostics.csv",
                   "supplement_diagnostics.csv"]
    diag = pd.concat([pd.read_csv(R / f).assign(stage=f.replace("_diagnostics.csv", ""))
                      for f in stage_files if (R / f).exists()], ignore_index=True)
    diag["converged"] = (diag.rhat_max <= C.PROTOCOL["mcmc"]["rhat_target"]) & (diag.ode_importance_efficiency >= 0.10)
    summary["mcmc_by_stage"] = diag.groupby("stage").agg(fits=("converged", "size"),
                                                          not_converged=("converged", lambda c: int((~c).sum()))).reset_index().to_dict("records")
    summary["mcmc"] = dict(fits=int(len(diag)), not_converged=int((~diag.converged).sum()), rhat_max=float(diag.rhat_max.max()),
                           rhat_over_1_05=int((diag.rhat_max > 1.05).sum()),
                           rhat_over_1_1=int((diag.rhat_max > 1.1).sum()),
                           ode_efficiency_min=float(diag.ode_importance_efficiency.min()),
                           ode_efficiency_median=float(diag.ode_importance_efficiency.median()),
                           ode_efficiency_below_0_10=int((diag.ode_importance_efficiency < 0.10).sum()),
                           median_mcmc_seconds=float(diag.mcmc_seconds.median()))
    diag.to_csv(R / "all_diagnostics.csv", index=False)

    if (R / "loro_points.csv").exists():
        lo = pd.read_csv(R / "loro_points.csv")
        lps = lo.groupby(["model", "series"]).agg(log_mae=("abs_log_error", "mean"),
                                                   coverage80=("covered80", "mean"),
                                                   n=("abs_log_error", "size")).reset_index()
        lps.to_csv(R / "loro_by_series.csv", index=False)
        w = lps.pivot_table(index="series", columns="model", values="log_mae").reset_index()
        md.append("\n## Within-series leave-one-reading-out (interpolation)\n")
        md.append(fmt_table(w, list(w.columns)))
        d = (w["hierarchical"] - w["single"])
        summary["loro"] = dict(per_series=dict(zip(w.series, d.round(4))), mean_difference=float(d.mean()),
                               macro_single=float(w.single.mean()), macro_hierarchical=float(w.hierarchical.mean()))

    if (R / "full_parameters.csv").exists():
        par = pd.read_csv(R / "full_parameters.csv")
        fig_parameters(par)
        sd_cols = [f"{n}_sd" for n in C.Q_NAMES]
        ratio = (par[par.model == "hierarchical"].set_index("series")[sd_cols]
                 / par[par.model == "single"].set_index("series")[sd_cols])
        summary["posterior_sd_ratio_hier_over_single"] = ratio.round(3).reset_index().to_dict("records")
        md.append("\n## Posterior SD ratio, partial pooling / single series (all readings)\n")
        md.append(fmt_table(ratio.reset_index(), ["series"] + sd_cols))
        md.append("\n## Posterior correlations (identifiability)\n")
        md.append(fmt_table(par, ["model", "series", "corr_logkclim_logitfclim0", "corr_logVmax_logkdiff", "sigma_median"]))
        summary["hyperparameters"] = json.loads((R / "full_hyperparameters.json").read_text())

    if (R / "supplement_points.csv").exists():
        sp = pd.read_csv(R / "supplement_points.csv")
        sp["seconds"] = np.nan
        sps = per_series(sp)
        sps.to_csv(R / "supplement_by_series.csv", index=False)
        smac = macro(sps)
        smac["model"] = smac.model.map(NAMES)
        md.append("\n## Secondary: Ustun cultivars (assumed 20 °C)\n")
        md.append(fmt_table(smac, ["k", "model", "series", "points", "log_mae", "mae", "coverage80"]))
        cherry_primary = main_ps[(main_ps.series == "Cherry") & (main_ps.model == "hierarchical")].set_index("k").log_mae
        cherry_plus = sps[(sps.series == "Cherry")].set_index("k").log_mae
        summary["negative_transfer_gap_cherry"] = {int(k): float(cherry_plus.get(k) - cherry_primary.get(k))
                                                   for k in (1, 2, 3) if k in cherry_plus and k in cherry_primary}

    if (R / "parity_cherry.json").exists():
        summary["parity"] = json.loads((R / "parity_cherry.json").read_text())
    if (R / "parity_gibbs_cherry.json").exists():
        summary["parity_gibbs"] = json.loads((R / "parity_gibbs_cherry.json").read_text())
    (R / "summary.json").write_text(json.dumps(summary, indent=2, default=float), encoding="utf-8")
    (R / "summary_tables.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(json.dumps({k: summary[k] for k in ("confirmatory", "mcmc") if k in summary}, indent=1, default=float))


if __name__ == "__main__":
    main()
