"""Figures for the Cranfield firmness study (re-creates the frozen forecasts; fits nothing to Chile)."""
from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import data as D
import ml
import run as R

FIG = D.HERE / "figures"
COL = {"mechanistic": "#003f5c", "mechanistic_rate_refit": "#58508d", "mlp": "#ef5675", "gp": "#ffa600",
       "ridge": "#bc5090", "population_mean": "#999999", "hybrid": "#2f9e44"}
NAME = {"mechanistic": "Mechanism (published rates)", "mechanistic_rate_refit": "Mechanism (rate refit)",
        "mlp": "Neural-net ensemble", "gp": "Gaussian process", "ridge": "Ridge",
        "population_mean": "Population mean", "hybrid": "Hybrid (ridge on residuals)"}


def chile_forecasts(k=1):
    W_tr, W_all = D.wide(D.spain()), D.wide(D.chile())
    W_te = W_all[~np.isnan(W_all.to_numpy(float)[:, :k]).any(1)]
    m = R.fit_mech(W_tr, R.SPAIN_DAYS)
    out = {"mechanistic": R.mech_forecasts(m, W_te, R.CHILE_DAYS, k)["median"]}
    for name in ("mlp", "gp", "ridge"):
        out[name] = R.ml_forecasts(R.ML_MODELS[name], W_tr, W_te, R.SPAIN_DAYS, R.CHILE_DAYS, k, R.SEED + 99)["median"]
    known = W_te.to_numpy(float)[:, :k]
    out["population_mean"] = ml.population_mean(W_tr, R.SPAIN_DAYS, known, R.CHILE_DAYS[:k], R.CHILE_DAYS[k:], "noBox")
    return W_te, out


def main():
    FIG.mkdir(exist_ok=True)
    k = 1
    W_te, f = chile_forecasts(k)
    Y = W_te.to_numpy(float)[:, k:]
    days = R.CHILE_DAYS[k:]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    obs_m, obs_s = np.nanmean(Y, 0), np.nanstd(Y, 0)
    ax[0].errorbar(days, obs_m, yerr=obs_s, fmt="o", color="k", capsize=3, label="Observed (mean ± SD, 59 fruit)", zorder=5)
    for name in ("mechanistic", "mlp", "gp", "ridge", "population_mean"):
        ax[0].plot(days, np.nanmean(f[name], 0), "-", color=COL[name], label=NAME[name])
    ax[0].axhline(R.CAL["ready_freq_hz"], color="grey", ls=":", lw=1)
    ax[0].text(days[-1], R.CAL["ready_freq_hz"] + 15, "≈ 7 lbf (ready)", ha="right", fontsize=7, color="grey")
    ax[0].set(xlabel="Day at 12 °C", ylabel="Resonant frequency (Hz)", ylim=(0, 2200),
              title="Chile (external): forecasts from day 0 only")
    ax[0].legend(fontsize=7)
    for name in ("mechanistic", "mlp", "gp", "population_mean"):
        ax[1].plot(days, np.nanmean(np.abs(f[name] - Y), 0), "o-", color=COL[name], label=NAME[name])
    ax[1].set(xlabel="Day at 12 °C", ylabel="Mean absolute error (Hz)", title="Error by forecast day (k = 1)")
    ax[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_chile_forecasts.png", dpi=160)
    plt.close(fig)

    s = pd.read_csv(D.HERE / "results" / "spain_scores.csv")
    c = pd.read_csv(D.HERE / "results" / "chile_scores.csv")
    s = s[s.fold.str.startswith("cv")]
    models = ["mlp", "gp", "ridge", "hybrid", "mechanistic", "mechanistic_rate_refit", "population_mean"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=False)
    for ax, kk in zip(axes, (1, 2)):
        a = s[s.k == kk].groupby("model").mae_hz.mean().reindex(models)
        b = c[c.k == kk].groupby("model").mae_hz.mean().reindex(models)
        x = np.arange(len(models))
        ax.bar(x - 0.2, a, 0.4, color="#9fb3c8", label="Spain, fruit-grouped CV (18 °C)")
        ax.bar(x + 0.2, np.minimum(b, 600), 0.4, color=[COL[m] for m in models], label="Chile, external (12 °C)")
        for xi, v in zip(x, b):
            if v > 600:
                ax.text(xi + 0.2, 605, f"{v:.0f}", ha="center", fontsize=7)
        ax.axhline(96, color="k", ls=":", lw=1)
        ax.text(len(models) - 0.5, 100, "noise floor ≈ 96 Hz", ha="right", fontsize=7)
        ax.set_xticks(x, [NAME[m].replace(" (", "\n(") for m in models], fontsize=7, rotation=45, ha="right")
        ax.set(title=f"k = {kk} reading(s) known", ylabel="MAE (Hz)", ylim=(0, 650))
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_spain_vs_chile.png", dpi=160)
    plt.close(fig)

    cal = D.destructive()
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.scatter(cal.freq, np.log10(cal.max_load_lbf), s=12, color="#003f5c")
    xs = np.linspace(cal.freq.min(), cal.freq.max(), 50)
    ax.plot(xs, R.CAL["alpha"] + R.CAL["beta"] * xs, color="k")
    ax.set(xlabel="Resonant frequency (Hz, mean of 2 lasers)", ylabel="log10 max load (lbf)",
           title=f"Calibration on 103 destructive Spain fruit (r = {R.CAL['r']:.2f})")
    fig.tight_layout()
    fig.savefig(FIG / "fig3_calibration.png", dpi=160)
    plt.close(fig)
    print(json.dumps({"figures": [p.name for p in FIG.glob("*.png")]}))


if __name__ == "__main__":
    main()
