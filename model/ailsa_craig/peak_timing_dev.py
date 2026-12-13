"""Peak-timing error of the leave-one-lab-out cold-start forecasts (development data only).

AI-written (Claude), 2026-12-13. Uses the base fold fits saved by fixes_lolo.py and the official v2 cold-start rule
from fixes_cold_official.py, evaluated on a fine time grid. Compares the forecast peak day with the observed peak day
and with a no-model guess (training-series mean observed peak day). Declared in the deviations log (2026-12-13 15:30).

Usage: .venv/Scripts/python.exe -I model/ailsa_craig/peak_timing_dev.py [variant]
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy.special import expit, logit

import fixes_cold_official as O

F, E, X, C, OUT = O.F, O.E, O.X, O.C, O.OUT


def observed_peak(ser):
    j = int(np.argmax(ser["y"]))
    return float(ser["t"][j]), float(ser["y"][j]), j in (0, len(ser["y"]) - 1)


def run(variant="base"):
    import json
    summ = json.loads((OUT / f"summary_{variant}.json").read_text(encoding="utf-8"))
    series = F.load_series(F.DEV_SERIES)
    temps = sorted({s["temp"] for s in series})
    rows = []
    for fold in summ["folds"]:
        held, sh = fold["held"], fold["shared"]
        train = [s for s in series if s["lab"] != held]
        test = [s for s in series if s["lab"] == held]
        ref, ok = O.reference(sh, temps)
        f0 = np.array([fold["f0"][s["id"]] for s in train])
        gaps = [float(logit(f0[i]) - ref[s["temp"]]) for i, s in enumerate(train)]
        groups = E.gap_groups(train, gaps)
        prob = X.VProblem(train, variant.replace("_seeded", ""))
        tr_peaks = [(observed_peak(s), E.STAGE.get(s["id"])) for s in train]
        tr_ok = [(p[0], st) for p, st in tr_peaks if not p[2]]
        for ser in test:
            gv, gw = E.pick_group(groups, ser["id"])
            grid = np.arange(ser["t"].min(), ser["t"].max() + 1e-9, 0.05)
            comps = []
            for g in gv:
                f0c = float(expit(ref[ser["temp"]] + (max(g, 0.05) if ok else g)))
                comps.append(np.log(np.clip(prob._sim(sh, f0c, ser, grid), 0, None) + C))
            pred = np.exp(np.asarray(gw) @ np.array(comps)) - C
            k = int(np.argmax(pred))
            t_obs, y_obs, cens = observed_peak(ser)
            stage = E.STAGE.get(ser["id"])
            same = [t for t, st in tr_ok if st == stage]
            guess_all = float(np.mean([t for t, _ in tr_ok]))
            guess_stage = float(np.mean(same)) if same else guess_all
            rows.append({"variant": variant, "held": held, "series": ser["id"], "stage": stage, "temp": ser["temp"],
                         "obs_peak_day": t_obs, "obs_peak_censored": cens, "fc_peak_day": float(grid[k]),
                         "fc_err_days": float(grid[k] - t_obs), "guess_all_err_days": guess_all - t_obs,
                         "guess_stage_err_days": guess_stage - t_obs,
                         "peak_height_log_ratio": float(np.log((pred[k] + C) / (y_obs + C)))})
    d = pd.DataFrame(rows)
    d.to_csv(OUT / f"peak_timing_dev{'' if variant == 'base' else '_' + variant}.csv", index=False)
    return d


def report(d):
    for name, sub in (("uncensored", d[~d.obs_peak_censored]), ("all", d)):
        a = sub.assign(fc=sub.fc_err_days.abs(), ga=sub.guess_all_err_days.abs(), gs=sub.guess_stage_err_days.abs())
        lab = a.groupby("held")[["fc", "ga", "gs"]].mean()
        print(f"{name}: n={len(a)} series, {lab.shape[0]} labs")
        print("  median |err| days  model %.2f  guess(all) %.2f  guess(stage) %.2f" % (a.fc.median(), a.ga.median(), a.gs.median()))
        print("  mean |err| days    model %.2f  guess(all) %.2f  guess(stage) %.2f" % (a.fc.mean(), a.ga.mean(), a.gs.mean()))
        print("  lab-mean |err|     model %.2f  guess(all) %.2f  guess(stage) %.2f" % (lab.fc.mean(), lab.ga.mean(), lab.gs.mean()))
        print("  labs model closer than guess(all): %d/%d, than guess(stage): %d/%d"
              % ((lab.fc < lab.ga).sum(), len(lab), (lab.fc < lab.gs).sum(), len(lab)))
        print("  within 1 day: %d/%d; within 2 days: %d/%d" % ((a.fc <= 1).sum(), len(a), (a.fc <= 2).sum(), len(a)))
        print("  median peak-height log ratio %.2f" % a.peak_height_log_ratio.median())


if __name__ == "__main__":
    d = run(sys.argv[1] if len(sys.argv) > 1 else "base")
    print(d.round(2).to_string(index=False))
    report(d)
