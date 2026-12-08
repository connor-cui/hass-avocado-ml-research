"""CFP-format (plain black) redraws of the Cranfield firmness figures made by ../figures.py.
AI-written (Claude).

Redraws, from saved files only (no model is fitted, no analysis is re-run, nothing outside this folder is written):
  figure_2.png/.pdf  <- fig2_spain_vs_chile.png : ../results/spain_scores.csv and ../results/chile_scores.csv (v1 run)
  figure_3.png/.pdf  <- fig3_calibration.png    : raw Spain destructive file (data/external/hass_cranfield_ldv/extracted/
                                                  'Spain LDV_destructive.csv', loaded with ../data.py's destructive())
                                                  and the saved fit in ../results/calibration.json
Skipped: fig1_chile_forecasts.png. Its forecast curves and per-day errors were never saved; they exist only by refitting
the mechanism and the ML models (figures.py calls run.fit_mech and run.ml_forecasts), so it is not redrawn here.
Numbering keeps the original figure numbers (no Figure 1 in this folder).
  python make_figures_cfp.py -> figures_cfp/figure_2, figure_3 (.png and .pdf) and figures_cfp/captions.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True        # add-only: no __pycache__ written next to the imported modules
OUT = Path(__file__).resolve().parent
HERE = OUT.parent
sys.path.insert(0, str(HERE.parent))   # model/ (plot_style)
sys.path.insert(0, str(HERE))          # this study (data.py, read-only loader)
import plot_style as PS  # noqa: E402
import data as D  # noqa: E402

MODELS = ["mlp", "gp", "ridge", "hybrid", "mechanistic", "mechanistic_rate_refit", "population_mean"]
LABEL = {"mlp": "Neural-net\nensemble", "gp": "Gaussian\nprocess", "ridge": "Ridge",
         "hybrid": "Hybrid\n(ridge on\nresiduals)", "mechanistic": "Mechanism\n(published\nrates)",
         "mechanistic_rate_refit": "Mechanism\n(rate refit)", "population_mean": "Population\nmean"}
CLIP = 600.0          # same clipping as the original figure; clipped bars are labelled with their value
NOISE_FLOOR = 96.0    # v1 'noise floor' line, as drawn in the original (withdrawn in the README errata)


def figure_2():
    s = pd.read_csv(HERE / "results" / "spain_scores.csv")
    c = pd.read_csv(HERE / "results" / "chile_scores.csv")
    s = s[s.fold.str.startswith("cv")]
    PS.apply()
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 1, figsize=(7.5, 6.0), sharex=True)
    x = np.arange(len(MODELS))
    w = 0.36
    for ax, kk, tag in zip(axes, (1, 2), ("(a)", "(b)")):
        a = s[s.k == kk].groupby("model").mae_hz.mean().reindex(MODELS)
        b = c[c.k == kk].groupby("model").mae_hz.mean().reindex(MODELS)
        ax.bar(x - w / 2, a, w, color=PS.WHITE, edgecolor=PS.BLACK, hatch="////", lw=0.8,
               label="Spain, fruit-grouped CV (18 °C)")
        ax.bar(x + w / 2, np.minimum(b, CLIP), w, color=PS.BLACK, edgecolor=PS.BLACK, lw=0.8,
               label="Chile, external (12 °C)")
        for xi, v in zip(x, b):
            if v > CLIP:
                ax.text(xi + w / 2, CLIP + 8, f"{v:.0f}", ha="center", va="bottom", fontsize=9)
        ax.axhline(NOISE_FLOOR, color=PS.BLACK, ls=":", lw=1.0, label="v1 noise floor (≈ 96 Hz)")
        ax.set_ylabel("MAE (Hz)")
        ax.set_ylim(0, 660)
        ax.set_yticks([0, 200, 400, 600])
        ax.text(-0.08, 1.04, tag, transform=ax.transAxes, ha="left", va="bottom", fontsize=11)
        ax.tick_params(axis="x", length=0)
    axes[0].legend(loc="upper left", bbox_to_anchor=(0.02, 1.0), ncol=1, fontsize=9.5)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels([LABEL[m] for m in MODELS], fontsize=9.5)
    fig.subplots_adjust(hspace=0.22)
    return fig


def figure_3():
    cal = D.destructive()
    CAL = json.loads((HERE / "results" / "calibration.json").read_text(encoding="utf-8"))
    fig, ax = PS.figure(width=7.5, height=3.6)
    ax.plot(cal.freq, np.log10(cal.max_load_lbf), "o", ms=4.5, mfc=PS.WHITE, mec=PS.BLACK, mew=0.8, ls="none",
            label=f"Destructive Spain fruit (n = {CAL['n']})")
    xs = np.linspace(cal.freq.min(), cal.freq.max(), 50)
    ax.plot(xs, CAL["alpha"] + CAL["beta"] * xs, "-", color=PS.BLACK, lw=1.4, label="Least-squares calibration line")
    ax.set_xlabel("Resonant frequency (Hz, mean of 2 lasers)")
    ax.set_ylabel("log$_{10}$ max load (lbf)")
    ax.legend(loc="upper left")
    return fig, cal, CAL


def main():
    OUT.mkdir(exist_ok=True)
    PS.save(figure_2(), OUT / "figure_2.png")
    fig, cal, CAL = figure_3()
    PS.save(fig, OUT / "figure_3.png")
    (OUT / "captions.md").write_text(f"""# Figure captions (CFP-paper format)

Redrawn from saved results by `make_figures_cfp.py`; numbering follows the original `figures/` folder.
Figure 1 (`fig1_chile_forecasts.png`) is not redrawn: its forecast curves were never saved and could only be
recreated by refitting the models.

**Figure 2.** Forecast Error on the Training Harvest (Spain) and the External Harvest (Chile), v1 Run.

*Note.* Mean absolute error (MAE, Hz) of per-fruit resonant-frequency forecasts, averaged over fruit. Panel (a) uses
one known reading per fruit (k = 1, day 0) and panel (b) two known readings (k = 2). Hatched bars are the Spain
cross-validation folds (18 °C); solid black bars are the external Chile test (12 °C, 59 fruit). Bars are clipped at
600 Hz and the clipped values are printed above them. The dotted line is the v1 "noise floor ≈ 96 Hz"; the README
errata (1 Dec 2026) withdraw that figure. These are the preregistered v1 scores (`results/spain_scores.csv`,
`results/chile_scores.csv`): the errata also note that v1 Spain folds were grouped by label rather than by fruit (about
3× too many units) and that the Chile k = 2 comparison is confounded for the ML models, so k = 1 is the clean
comparison. Corrected exploratory (v2) scores are in `results_v2/`. Data: Landahl and Terry, Cranfield University,
doi 10.17862/cranfield.rd.11764188 (CC BY 4.0).

**Figure 3.** Calibration of Resonant Frequency Against Destructive Firmness, Spain Harvest.

*Note.* Open circles are the {CAL['n']} usable destructive Spain fruit (frequency is the mean of the two lasers; impacts
outside 250–2,500 Hz are treated as failed). The solid line is the least-squares fit log10(max load, lbf) =
{CAL['alpha']:.3f} + {CAL['beta']:.5f} × frequency (r = {CAL['r']:.2f}, residual SD = {CAL['resid_sd']:.3f}), from
`results/calibration.json`. The calibration sets the ready-to-eat bound of 7 lbf at about {CAL['ready_freq_hz']:,.0f} Hz.
Data: Landahl and Terry, Cranfield University (CC BY 4.0).
""", encoding="utf-8")
    print("written:", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
