"""Held-out cold-start forecasts in the development leave-one-lab-out (one panel per scored series).

Usage: python -I scripts/micro_tom/plot_cold_mt.py [--tag lolo_primary_mt]
Writes results/micro_tom_fit/fig_cold_<tag>.png. Points are digitised measurements; lines are forecasts made
without any of the series' own lab (model: dense curve; SITAR: at the observed times). Both are drawn after
centring on the log scale, which is what the shape score compares. Unstated temperatures use the middle grid row.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.micro_tom import diagnostics_mt as D  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"


def centred(y, c):
    z = np.log(np.asarray(y, float) + c)
    return z - z.mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    a = ap.parse_args()
    series_all = F.load_series(sets_mt.SETS["primary"])
    by_id = {s["id"]: s for s in series_all}
    panels = []
    for p in sorted(OUT.glob(f"lolo_{a.tag}_P*.json")):
        fold = json.loads(p.read_text())
        prob, x = D.rebuild(fold, series_all)
        shared, _, _ = prob.unpack(x)
        for sid in fold["test"]:
            rows = [r for r in fold["rows"] if r["series"] == sid]
            panels.append((fold, prob, shared, by_id[sid], rows[len(rows) // 2]))
    n = len(panels)
    ncol = 4
    fig, axes = plt.subplots(int(np.ceil(n / ncol)), ncol, figsize=(4 * ncol, 3.3 * np.ceil(n / ncol)), squeeze=False)
    for ax, (fold, prob, shared, ser, r) in zip(axes.flat, panels):
        t, y, c = ser["t"], ser["y"], ser["c"]
        zo = centred(y, c)
        zm_obs = np.log(np.asarray(r["mech_cold_pred"]) + c)
        tt = np.linspace(0, t.max(), 200)
        s2 = dict(ser)
        s2["t"] = tt
        dense = E.mech_cold(prob, shared, r["pooled_gap"], s2, r["T"])
        zd = np.log(dense + c) - zm_obs.mean()
        ax.plot(t, zo, "ko", ms=4, label="measured")
        ax.plot(tt, zd, "-", color="tab:blue", label=f"model ({r['mech_cold_shape']:.2f})")
        ax.plot(t, centred(r["sitar_cold_pred"], c), "s--", color="tab:orange", ms=3,
                label=f"SITAR ({r['sitar_cold_shape']:.2f})")
        temp = f"{r['T']:.0f} C" + ("" if r["temp_stated"] else " (unstated)")
        ax.set_title(f"{ser['id']}  held-out lab {fold['held']}  {temp}", fontsize=9)
        ax.set_xlabel("days from harvest", fontsize=8)
        ax.set_ylabel("centred log(ethylene + c)", fontsize=8)
        ax.legend(fontsize=7)
    for ax in list(axes.flat)[n:]:
        ax.axis("off")
    fig.suptitle(f"Development cold-start forecasts ({a.tag}); shape score in brackets, lower is better", fontsize=11)
    fig.tight_layout()
    out = OUT / f"fig_cold_{a.tag}.png"
    fig.savefig(out, dpi=110)
    print(out)


if __name__ == "__main__":
    main()
