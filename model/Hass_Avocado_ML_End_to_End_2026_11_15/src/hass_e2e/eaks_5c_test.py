"""Untouched 5 C test (declaration: results/ml_benchmark/UNTOUCHED_5C_TEST_DECLARATION.md).

Each digitised Eaks Fig. 5 series is appended to E69 as an extra group and treated as the held-out outer group,
so training always uses the 7 E69 series and nothing else. The same nested benchmark code is reused unchanged.
"""

from __future__ import annotations

import csv
from concurrent.futures import ProcessPoolExecutor

from . import ml_benchmark as mb  # imports model_adapters first (.deps path)
import numpy as np

from .common import PROJECT, write_json, write_rows

DATA = PROJECT / "data" / "reviewed" / "eaks1983_fig5_5C_digitized.csv"
FIXED = ("gradient_boosting", "feature_log", "physiology", "none")
_ORIGINAL = mb.build_e69


def load_5c():
    rows = []
    with DATA.open(encoding="utf-8") as handle:
        for i, r in enumerate(csv.DictReader(handle)):
            t, w, d = float(r["storage_temperature_C"]), float(r["storage_weeks"]), float(r["day_at_20C"])
            rows.append(dict(id=f"EAKS5C-{i:03d}", group=r["series"], day=d, storage_t=t, weeks=w, chilled=0.0,
                             thermal=mb.thermal_days([(t, 7 * w), (20.0, d)]), y=float(r["ethylene_uL_kg_h"])))
    return rows


def _job(args):
    series, configs, settings = args
    extra = [r for r in load_5c() if r["group"] == series]
    mb.build_e69 = lambda: _ORIGINAL() + extra  # held out = this series only; training = the 7 E69 series
    try:
        return mb._outer_job(("E69", series, configs, {}, settings))
    finally:
        mb.build_e69 = _ORIGINAL


def run(out_dir, workers=11, chunk=24):
    mb.SETTINGS.update(mb.ROUNDS[2])
    settings = dict(mb.SETTINGS)
    configs = mb.configurations("E69")
    series = sorted({r["group"] for r in load_5c()})
    jobs = [(s, configs[i:i + chunk], settings) for s in series for i in range(0, len(configs), chunk)]
    bases, results = {}, []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for base, res in pool.map(_job, jobs):
            bases[base["held"]] = base
            results += res
    write_json(out_dir / "raw_results.json", dict(bases=list(bases.values()), results=results))
    return summarize(out_dir, bases, results)


def _name(r):
    return "|".join((r["model"], r["mode"], r["features"], r["synthetic"]))


def summarize(out_dir, bases, results):
    by = {}
    for r in results:
        if r["inner_score"] is not None and None not in r["predictions"]:
            by.setdefault(r["held"], []).append(r)
    rows, curves = [], {}
    for s in sorted(bases):
        b, cands = bases[s], sorted(by[s], key=lambda r: r["inner_score"])
        obs = np.array(b["observed"])

        def mae(p):
            return float(np.mean(np.abs(np.asarray(p, float) - obs)))

        best = cands[0]
        pick = None if b["mechanism_inner_score"] <= best["inner_score"] else best
        xgb = next(r for r in cands if r["model"] == "xgboost")
        fixed = next(r for r in cands if (r["model"], r["mode"], r["features"], r["synthetic"]) == FIXED)
        preds = dict(mechanism=b["mechanism"], select_all=b["mechanism"] if pick is None else pick["predictions"],
                     family_xgboost=xgb["predictions"], fixed_leaderboard_winner=fixed["predictions"],
                     ensemble_top5=np.mean([c["predictions"] for c in cands[:5]], axis=0).tolist())
        chosen = dict(select_all="mechanism" if pick is None else _name(pick), family_xgboost=_name(xgb),
                      fixed_leaderboard_winner=_name(fixed), ensemble_top5=";".join(_name(c) for c in cands[:5]))
        for name, p in preds.items():
            rows.append(dict(series=s, candidate=name, mae=mae(p), chosen=chosen.get(name, "")))
        curves[s] = dict(days=b["days"], observed=b["observed"], **{k: list(map(float, v)) for k, v in preds.items()})
    write_rows(out_dir / "per_series.csv", rows)
    mech = {r["series"]: r["mae"] for r in rows if r["candidate"] == "mechanism"}
    summary = []
    for n in dict.fromkeys(r["candidate"] for r in rows):
        per = {r["series"]: r["mae"] for r in rows if r["candidate"] == n}
        better = sum(per[s] < mech[s] for s in per)
        mean = float(np.mean(list(per.values())))
        summary.append(dict(candidate=n, equal_series_mae=mean, series_better_than_mechanism=better,
                            **{f"mae_{s}": v for s, v in per.items()},
                            generalises=bool(n != "mechanism" and mean < np.mean(list(mech.values())) and better >= 2)))
    write_rows(out_dir / "summary.csv", summary)
    write_json(out_dir / "curves.json", curves)
    _figure(out_dir, curves)
    return summary


def _figure(out_dir, curves):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, len(curves), figsize=(5 * len(curves), 3.8), squeeze=False)
    style = dict(mechanism=("-", "#c33"), select_all=("-", "#3b7dd8"), family_xgboost=("--", "#7b3fbf"),
                 fixed_leaderboard_winner=(":", "#e08a00"), ensemble_top5=("--", "#2a9d5c"))
    for ax, (s, c) in zip(axes[0], curves.items()):
        ax.errorbar(c["days"], c["observed"], yerr=15, fmt="ko", ms=4, capsize=2,
                    label="measured (digitised, never trained on)")
        for k, (ls, col) in style.items():
            ax.plot(c["days"], c[k], ls, color=col, label=k)
        ax.set_title(f"{s}, then 20 C")
        ax.set_xlabel("day at 20 C")
    axes[0][0].set_ylabel("ethylene (uL/kg/h)")
    axes[0][0].legend(fontsize=7)
    fig.savefig(out_dir / "fig_untouched_5C_test.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
