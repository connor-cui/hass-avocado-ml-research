"""Observed vs fitted ethylene for a Micro-Tom development fit (one panel per series, log scale).

Usage: python -I scripts/micro_tom/plot_fit_mt.py [--tag dev_full_mt]
Writes results/micro_tom_fit/fig_fit_<tag>.png. Points are digitised measurements; lines are the fitted model
(with the series' own f0 and lab scale), drawn on a dense time grid.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import identify_mt as I  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="dev_full_mt")
    a = ap.parse_args()
    meta, x, series, o = I.load_fit(a.tag)
    p = I.make_problem(F.Problem, series, meta, o)
    shared, f0, s = p.unpack(x)
    n = len(series)
    cols = 3
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(11, 3.1 * rows), squeeze=False)
    for i, ser in enumerate(series):
        ax = axes[i // cols][i % cols]
        tt = np.linspace(0, max(ser["t"]) * 1.05, 200)
        yh = p.predict(shared, f0[i], s[p.lab_idx[i]], ser, times=tt)
        ax.plot(tt, yh + ser["c"], color="#3b6ea5", lw=1.6, label="model fit")
        ax.plot(ser["t"], ser["y"] + ser["c"], "o", color="#222222", ms=4, label="digitised data")
        ax.set_yscale("log")
        temp = f"{ser['temp']:.0f} C" + ("" if ser["temp_stated"] else " (unstated)")
        ax.set_title(f"{ser['id']}  {ser['lab']}  {ser['stage']}, {temp}", fontsize=9)
        ax.set_xlabel("days from harvest", fontsize=8)
        ax.set_ylabel("ethylene + c", fontsize=8)
        ax.tick_params(labelsize=7)
    for j in range(n, rows * cols):
        axes[j // cols][j % cols].axis("off")
    axes[0][0].legend(fontsize=7, frameon=False)
    fig.suptitle(f"Micro-Tom development fit ({a.tag}); sigma = {p.sigma:.2f} on the log scale", fontsize=10)
    fig.tight_layout()
    out = F.OUT / f"fig_fit_{a.tag}.png"
    fig.savefig(out, dpi=130)
    print(out)


if __name__ == "__main__":
    main()
