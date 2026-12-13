"""Figure: the ethylene-loop threshold in the published Hass ODE and the observed storage effect.
AI-written (Claude), 13 Dec 2026. Post hoc; uses diag_threshold.py / eval_full.py outputs and model-only sims.
  python make_fig_threshold.py -> figures/fig_threshold.png (+ .svg), figures/fig_threshold_data.csv
Panel A: loop gain G(T) = Vmax k_clim(T) R0(1-R0) / (0.016 k_diff(T)) at the start state (production / loss of
internal ethylene); G < 1 means stored fruit lose ethylene. Central parameters and the 5-95% band over 4,000
Monte Carlo draws (Table 2 marginals, the frozen draw rule).
Panel B: log ratio of post-storage to unstored days to firmness < 15 N at 20 C after 14 or 28 d storage
(model, central parameters) and observed mean contrasts per storage-temperature band (database S blocks, all durations).
"""
import csv
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diag_threshold as D  # noqa: E402

BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"


def gain(T, p=D.CP, E=D.CE, r0=D.R0):
    TK = T + 273.15
    inv = 1 / D.M.REFERENCE_K - 1 / TK
    kd = p[1] * math.exp(E[0] * inv / D.M.GAS_CONSTANT)
    kc = p[2] * math.exp(E[1] * inv / D.M.GAS_CONSTANT)
    return p[0] * kc * r0 * (1 - r0) / (0.016 * kd)


def main():
    out = HERE / "figures"; out.mkdir(exist_ok=True)
    Ts = np.linspace(-2, 25, 109)
    g0 = np.array([gain(t) for t in Ts])
    rng = np.random.default_rng(20261208)
    draw = lambda k: max(rng.normal(*D.FP.TABLE2[k]), 0.05 * D.FP.TABLE2[k][0])
    G = []
    for _ in range(4000):
        p = (draw("Vmax"), draw("kdiff"), draw("kclim"), draw("kEsoft"), draw("kEHue"))
        E = (draw("Eadiff"), draw("Eaclim"), draw("EaEsoft"), draw("EaEHue"))
        G.append([gain(t, p, E) for t in Ts])
    G = np.array(G); lo, hi = np.quantile(G, [0.05, 0.95], axis=0)
    diag = json.loads((HERE / "results" / "diag_threshold.json").read_text(encoding="utf-8"))
    grid = diag["two_phase_grid_central"]
    sts = sorted({int(k.split("_")[0]) for k in grid})
    m14 = [grid[f"{s}_14"]["log_contrast_firm15"] for s in sts]
    m28 = [grid[f"{s}_28"]["log_contrast_firm15"] for s in sts]
    ef = json.loads((HERE / "results" / "eval_full.json").read_text(encoding="utf-8"))["S"]["by_storage_T"]
    mids = {"a: <=2.5C": 1.5, "b: 3-5C": 4.2, "c: 5.5-7.5C": 6.5, "d: 8-12C": 10.0, "e: >12C": 13.0}
    obs = [(mids[k], v["mean_obs_contrast"], v["n"], v["n_sources"]) for k, v in ef.items() if k in mids and "mean_obs_contrast" in v]

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2})
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.6), constrained_layout=True)
    for ax in (a, b):
        ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.axvspan(0, 12, color="#f2f2f2", zorder=0)
    a.fill_between(Ts, lo, hi, color=BLUE, alpha=0.18, lw=0, label="model, 5-95% of parameter draws")
    a.plot(Ts, g0, color=BLUE, lw=2, label="model, published parameters")
    a.axhline(1, color=INK2, lw=1, ls="--")
    a.set_yscale("log")
    ts = diag["T_star_central_C"]
    a.set_ylim(0.3, 8)
    a.set_yticks([0.5, 1, 2, 4]); a.set_yticklabels(["0.5", "1", "2", "4"]); a.minorticks_off()
    a.plot([ts], [1], "o", color=INK, ms=4, zorder=6)
    a.annotate(f"T* = {ts:.1f} °C", xy=(ts, 1), xytext=(ts + 2.5, 0.6), color=INK, fontsize=8.5,
               arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    a.text(0.4, 6.0, "cold storage 0-12 °C", color=INK2, fontsize=7.5)
    a.text(13.0, 0.36, "G < 1: stored fruit lose ethylene", color=INK2, fontsize=7.5)
    a.set_xlabel("Storage temperature (°C)"); a.set_ylabel("Loop gain G (production / loss)")
    a.set_title("A  Ethylene loop gain at the start state", loc="left", fontsize=9.5, color=INK)
    a.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0, 0.93))
    b.axhline(0, color=INK2, lw=1)
    b.plot(sts, m14, color=BLUE, lw=2, ls=(0, (4, 2)), label="model, 14 d storage")
    b.plot(sts, m28, color=BLUE, lw=2, label="model, 28 d storage")
    b.scatter([o[0] for o in obs], [o[1] for o in obs], s=46, color=ORANGE, edgecolor="white", lw=1.5, zorder=5,
              label="observed mean (database, all durations)")
    for x, y, n, ns in obs:
        b.annotate(f"n={n}, {ns} src", (x, y), xytext=(4, -11), textcoords="offset points", fontsize=7, color=INK2)
    b.set_ylim(-3.0, 0.6); b.set_xlim(-0.5, 14.8)
    b.set_xlabel("Storage temperature (°C)"); b.set_ylabel("log(post-storage days / unstored days)")
    b.set_title("B  Effect of storage on later ripening", loc="left", fontsize=9.5, color=INK)
    b.text(0.3, 0.32, "above 0: storage delays ripening", color=INK2, fontsize=7.5)
    b.legend(frameon=False, fontsize=7.5, loc="lower left")
    fig.savefig(out / "fig_threshold.png", dpi=200); fig.savefig(out / "fig_threshold.svg")
    with open(out / "fig_threshold_data.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["panel", "x", "series", "y", "lo", "hi", "n"])
        for t, g, l_, h_ in zip(Ts, g0, lo, hi):
            w.writerow(["A", round(t, 2), "gain_central", g, l_, h_, ""])
        for s, y14, y28 in zip(sts, m14, m28):
            w.writerow(["B", s, "model_14d", y14, "", "", ""]); w.writerow(["B", s, "model_28d", y28, "", "", ""])
        for x, y, n, ns in obs:
            w.writerow(["B", x, "observed_band_mean", y, "", "", n])
    print("saved", out / "fig_threshold.png")


if __name__ == "__main__":
    main()
