"""Exploratory figure: held-out cold forecasts against the oracle-onset versions (development data only).

Usage: python -I scripts/micro_tom/plot_oracle_mt.py [--tag lolo_primary_mt]
Writes results/micro_tom_fit/fig_oracle_<tag>.png. For each scored series: measured points, the model's cold
forecast, the model with only its initial climacteric state set from the observed peak day (oracle f0, kinetics
unchanged), and SITAR with its shift set from the same peak day. Oracle curves use the scored series' own peak day,
so they are diagnostic checks, not forecasts. Curves are centred over the observed times on the log scale.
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
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "micro_tom"))
from form_compare_mt import shifted  # noqa: E402
from model.micro_tom import diagnostics_mt as D  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    a = ap.parse_args()
    series_all = F.load_series(sets_mt.SETS["primary"])
    by_id = {s["id"]: s for s in series_all}
    f0tab = pd.read_csv(OUT / f"oracle_f0_{a.tag}.csv").set_index("series")
    ontab = pd.read_csv(OUT / f"oracle_onset_{a.tag}.csv").set_index("series")
    panels = []
    for p in sorted(OUT.glob(f"lolo_{a.tag}_P*.json")):
        fold = json.loads(p.read_text())
        prob, x = D.rebuild(fold, series_all)
        shared, _, _ = prob.unpack(x)
        train = [s for s in series_all if s["id"] in fold["train"]]
        trax = E.with_axis(train)
        sit = E.fit_sitar_rule(trax)
        for sid in fold["test"]:
            rows = [r for r in fold["rows"] if r["series"] == sid]
            panels.append((fold, prob, shared, trax, sit, by_id[sid], rows[len(rows) // 2]))
    n = len(panels)
    ncol = 4
    fig, axes = plt.subplots(int(np.ceil(n / ncol)), ncol, figsize=(4 * ncol, 3.3 * np.ceil(n / ncol)), squeeze=False)
    for ax, (fold, prob, shared, trax, sit, ser, r) in zip(axes.flat, panels):
        sid, t, y, c, T = ser["id"], ser["t"], ser["y"], ser["c"], r["T"]
        tt = np.linspace(0, t.max(), 200)
        zo = np.log(y + c)
        ax.plot(t, zo - zo.mean(), "ko", ms=4, label="measured")
        for gap, style, label in ((r["pooled_gap"], ":", f"model cold ({f0tab.loc[sid, 'model_cold']:.2f})"),
                                  (f0tab.loc[sid, "oracle_gap"], "-",
                                   f"model, onset from peak ({f0tab.loc[sid, 'model_oracle_f0']:.2f})")):
            z_obs = np.log(E.mech_cold(prob, shared, gap, ser, T) + c)
            z_den = np.log(E.mech_cold(prob, shared, gap, E.ser_at(ser, T, times=tt), T) + c)
            ax.plot(tt, z_den - z_obs.mean(), style, color="tab:blue", label=label)
        sb = shifted(lambda s2, T_: E.sitar_cold(sit, trax, s2, T_)[0], ser, T, allow_negative=True)
        sh = float(ontab.loc[sid, "sitar_shift_d"])
        z_obs = np.log(sb(t - sh) + c)
        z_den = np.log(sb(tt - sh) + c)
        ax.plot(tt, z_den - z_obs.mean(), "--", color="tab:orange",
                label=f"SITAR, onset from peak ({f0tab.loc[sid, 'sitar_oracle_shift']:.2f})")
        temp = f"{T:.0f} C" + ("" if r["temp_stated"] else " (unstated)")
        ax.set_title(f"{sid}  held-out lab {fold['held']}  {temp}", fontsize=9)
        ax.set_xlabel("days from harvest", fontsize=8)
        ax.set_ylabel("centred log(ethylene + c)", fontsize=8)
        ax.legend(fontsize=6.5)
    for ax in list(axes.flat)[n:]:
        ax.axis("off")
    fig.suptitle("Development check (exploratory): onset set from the observed peak day; shape score in brackets, "
                 "lower is better. Diagnostic, not a forecast.", fontsize=10)
    fig.tight_layout()
    out = OUT / f"fig_oracle_{a.tag}.png"
    fig.savefig(out, dpi=110)
    print(out)


if __name__ == "__main__":
    main()
