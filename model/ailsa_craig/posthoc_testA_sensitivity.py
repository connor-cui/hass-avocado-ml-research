"""POST HOC test-A sensitivity to the assumed temperature and to digitisation error (2026-12-07).

AI-written code (Claude). Logged in docs/ailsa_craig_deviations_log.md (12-07 row) before running. It explains the
registered test-A result; it never re-scores it, and docs/ailsa_craig_testA_RESULT_20261206.md stays the verdict.

What it does, per development set (run once per AC_DEV_SET, like the frozen scorer's workers):
  * Rebuilds the frozen models exactly as model/ailsa_craig/score_testA.py's worker does (same frozen fits, same
    functions, same development data). The CV prior strengths are read from the saved settings_{sfx}.json, so
    nothing is re-tuned. The frozen scorer is imported for its constants only; it is not run or edited.
  * Reproduction check: the grid-weighted cold and warm predictions must equal the saved
    results/ailsa_craig_testA/scored/predictions_{sfx}.csv (max abs difference printed; must be < 1e-8).
  * Temperature: predictions at each single grid temperature (19.0-25.0 C, step 0.5), cluster scores and the
    Gwanpua-minus-comparator difference for each of the 6 registered comparisons. Pre-set classification of the
    registered (observed) direction in both clusters: robust (every temperature), conditional (some), none.
  * Digitisation: observed log values perturbed by Normal(0, k x sd_dig), k = 0, 1, 2 (sd_dig = per-point
    digitisation SD on the log scale from fit_ac.load_series). Cold: 200 draws, saved predictions (cold uses no
    series points). Warm: 50 draws, the first two (input) points and the scored points perturbed, predictions
    recomputed with the frozen grid weights. Seed 20261207. Reports the share of draws in which each cluster keeps
    its registered direction.
Outputs: results/ailsa_craig_testA/posthoc/sensitivity_temperature{sfx}.csv, sensitivity_temperature_summary{sfx}.csv,
sensitivity_digitisation{sfx}.csv.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import json  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import score_testA as S  # noqa: E402  (constants only)
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import baseline_meancurve as MC  # noqa: E402
from model.ailsa_craig import baseline_funcmean as FM  # noqa: E402

SCORED = ROOT / "results" / "ailsa_craig_testA" / "scored"
OUT = ROOT / "results" / "ailsa_craig_testA" / "posthoc"
GW = S.GW
SEED = 20261207


def build(sfx):
    C = F.C_LOG
    for sid, st in S.STAGE_TEST.items():
        E.STAGE.setdefault(sid, st)
        assert E.STAGE[sid] == st, sid                 # parity with the frozen worker (critique A, 12-07)
    dev = F.load_series(F.DEV_SERIES)
    meta = json.loads((F.OUT / f"fit_qss_k15_lw{sfx}.json").read_text())
    if meta.get("options_only"):                       # parity with the frozen worker (critique A, 12-07)
        raise SystemExit(f"fit_qss_k15_lw{sfx}.json is not a full fit")
    prob = E.problem_from_meta(dev, meta)
    shared, f0, _ = prob.unpack(E.load_best(f"qss_k15_lw{sfx}"))
    gaps = [E.gap_of(prob, shared, s["temp"], f0[i]) for i, s in enumerate(dev)]
    groups = E.gap_groups(dev, gaps)
    tp = E.fit_template(dev)
    dev_ids = [s["id"] for s in dev]
    km = MC.build_curve(dev, MC.PRIMARY_H)
    fm = FM.build_functional(dev, "flat")
    pooled = float(np.mean(np.concatenate([np.log(s["y"] + C) for s in dev])))
    settings = json.loads((SCORED / f"settings{sfx}.json").read_text())
    lam_t, lam_m = settings["lambda_template"], settings["lambda_meancurve"]

    def lg(y):
        return np.log(np.clip(y, 0, None) + C)

    def cold_log(name, ser):
        if name == GW:
            gv, gw = E.pick_group(groups, ser["id"])
            return gw @ lg(E.mech_cold_components(prob, shared, gv, ser))
        if name == "Template (hand-set prior)":
            return lg(E.templ_cold(tp, ser, dev_ids))
        if name == "Mean curve (h=2 d)":
            return km(MC.t25(ser))
        if name == "Mean curve, functional (flat ends)":
            return fm(MC.t25(ser))
        if name == "Naive":
            return np.full(len(ser["t"]), pooled)
        raise KeyError(name)

    def warm_log(name, ser):
        if name == GW:
            gv, gw = E.pick_group(groups, ser["id"])
            mu, sd = E.weighted_mean_sd(gv, gw)
            return lg(E.mech_warm_emp(prob, shared, ser, mu, sd, k_fit=2))
        if name == "Template (hand-set prior)":
            return lg(E.templ_warm(tp, ser, k_fit=2, sd_mult=1.0))
        if name == "Template (CV prior strength)":
            return lg(E.templ_warm(tp, ser, k_fit=2, sd_mult=lam_t))
        if name == "Mean curve h=2 d (CV prior strength)":
            return lg(MC.warm(km, ser, k_fit=2, sd_mult=lam_m))
        if name == "Naive":
            return lg(np.full(len(ser["t"]), np.mean(ser["y"][:2])))
        raise KeyError(name)
    return cold_log, warm_log


COLD = [GW, "Mean curve, functional (flat ends)", "Mean curve (h=2 d)", "Template (hand-set prior)", "Naive"]
WARM = [GW, "Template (CV prior strength)", "Template (hand-set prior)", "Mean curve h=2 d (CV prior strength)",
        "Naive"]


def shape(z, zc):
    return float(np.sqrt(np.mean(((z - z.mean()) - (zc - zc.mean())) ** 2)))


def warm_err(z, zw):
    return float(np.sqrt(np.mean((z[2:] - zw[2:]) ** 2)))


def cluster_diffs(scores):
    """scores: {(sid, task, model): value} for headline series -> {(task, comp, cluster): diff}."""
    out = {}
    for task, comp, _, _ in S.COMPARISONS:
        for cl in ("BTI network", "Huazhong"):
            ids = [s for s in S.HEADLINE if S.CLUSTER[s] == cl]
            g = np.mean([scores[(s, task, GW)] for s in ids])
            c = np.mean([scores[(s, task, comp)] for s in ids])
            out[(task, comp, cl)] = g - c
    return out


def main():
    sfx = F.RUN_SUFFIX
    label = {"_x4": "4-lab (primary)", "_scr": "5-lab (sensitivity)"}[sfx]
    cold_log, warm_log = build(sfx)
    C = F.C_LOG
    sers = {s["id"]: s for s in F.load_series(S.HEADLINE, default_temp=S.ASSUMED_T)}
    T, W = S.T_GRID, S.W_GRID

    # per-temperature predictions (grid x points) for every series, model and task
    pc = {(sid, m): np.array([cold_log(m, dict(s, temp=float(t))) for t in T]) for sid, s in sers.items() for m in COLD}
    pw = {(sid, m): np.array([warm_log(m, dict(s, temp=float(t))) for t in T]) for sid, s in sers.items() for m in WARM}

    # reproduction check against the saved frozen predictions
    saved = pd.read_csv(SCORED / f"predictions{sfx}.csv")
    worst = 0.0
    for task, preds in (("cold", pc), ("warm", pw)):
      for (sid, m), a in preds.items():
        g = saved[(saved["Series"] == sid) & (saved["Task"] == task) & (saved["Model"] == m)].sort_values("Index")
        worst = max(worst, float(np.max(np.abs(W @ a - g["Pred log(y+0.1)"].to_numpy()))))  # noqa: E111
    print(f"{label}: reproduction max |diff| vs saved predictions = {worst:.2e}")
    if worst > 1e-8:
        raise SystemExit("reproduction check failed; stopping (nothing written)")

    # registered (observed) direction per comparison and cluster, from the saved verdicts
    if "--combos" in sys.argv:
        return combos(sfx, label, sers, pc, pw)
    ver = pd.read_csv(SCORED / "verdicts.csv")
    ver = ver[ver["Set"] == label]
    reg = {}
    for task, comp, _, _ in S.COMPARISONS:
        r = ver[ver["Comparison"] == f"{GW} vs {comp}"].iloc[0]
        for cl in ("BTI network", "Huazhong"):
            reg[(task, comp, cl)] = np.sign(r[f"{cl}: diff (Gwanpua - comparator)"])

    # temperature sweep
    rows = []
    for i, t in enumerate(T):
        sc = {}
        for sid, s in sers.items():
            z = np.log(s["y"] + C)
            for m in COLD:
                sc[(sid, "cold", m)] = shape(z, pc[(sid, m)][i])
            for m in WARM:
                sc[(sid, "warm", m)] = warm_err(z, pw[(sid, m)][i])
        for (task, comp, cl), d in cluster_diffs(sc).items():
            rows.append({"Set": label, "Temperature (C)": float(t), "Task": task, "Comparison": f"{GW} vs {comp}",
                         "Cluster": cl, "Diff (Gwanpua - comparator)": d,
                         "Registered direction kept": bool(np.sign(d) == reg[(task, comp, cl)])})
    tdf = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    tdf.to_csv(OUT / f"sensitivity_temperature{sfx}.csv", index=False)
    summ = []
    for (task, comp), g in tdf.groupby(["Task", "Comparison"], sort=False):
        both = g.groupby("Temperature (C)")["Registered direction kept"].all()
        k = int(both.sum())
        summ.append({"Set": label, "Task": task, "Comparison": comp,
                     "Registered direction (BTI, Huazhong)": " / ".join(
                         "Gwanpua lower" if reg[(task, comp.split(' vs ', 1)[1], cl)] < 0 else "Gwanpua higher"
                         for cl in ("BTI network", "Huazhong")),
                     "Grid temperatures where both clusters keep it": f"{k}/{len(T)}",
                     "Class (pre-set)": "robust" if k == len(T) else "conditional" if k > 0 else "none",
                     "Diff range BTI": f"{g[g.Cluster == 'BTI network']['Diff (Gwanpua - comparator)'].min():.3f} to "
                                       f"{g[g.Cluster == 'BTI network']['Diff (Gwanpua - comparator)'].max():.3f}",
                     "Diff range Huazhong": f"{g[g.Cluster == 'Huazhong']['Diff (Gwanpua - comparator)'].min():.3f} to "
                                            f"{g[g.Cluster == 'Huazhong']['Diff (Gwanpua - comparator)'].max():.3f}"})
    sdf = pd.DataFrame(summ)
    sdf.to_csv(OUT / f"sensitivity_temperature_summary{sfx}.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 20):
        print(sdf.to_string(index=False))

    # digitisation propagation
    rng = np.random.default_rng(SEED)
    cold_w = {(sid, m): W @ pc[(sid, m)] for sid in sers for m in COLD}
    drows = []
    for k in (0, 1, 2):
        for task, ndraw in (("cold", 200), ("warm", 50)):
            n = 1 if k == 0 else ndraw
            kept = {key: 0 for key in reg if key[0] == task}
            for _ in range(n):
                sc = {}
                for sid, s in sers.items():
                    z = np.log(s["y"] + C) + k * s["sd_dig"] * rng.standard_normal(len(s["y"]))
                    if task == "cold":
                        for m in COLD:
                            sc[(sid, "cold", m)] = shape(z, cold_w[(sid, m)])
                    else:
                        sp = dict(s, y=np.clip(np.exp(z) - C, 0, None))
                        for m in WARM:
                            zw = W @ np.array([warm_log(m, dict(sp, temp=float(t))) for t in T])
                            sc[(sid, "warm", m)] = warm_err(z, zw)
                for key, v in cluster_diffs_task(sc, task).items():
                    kept[key] += int(np.sign(v) == reg[key])
            for (tk, comp, cl), cnt in kept.items():
                drows.append({"Set": label, "Task": tk, "Comparison": f"{GW} vs {comp}", "Cluster": cl,
                              "Noise multiple k (x sd_dig)": k, "Draws": n, "Share keeping registered direction":
                              cnt / n})
    ddf = pd.DataFrame(drows)
    ddf.to_csv(OUT / f"sensitivity_digitisation{sfx}.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 20):
        print(ddf.pivot_table(index=["Task", "Comparison", "Cluster"], columns="Noise multiple k (x sd_dig)",
                              values="Share keeping registered direction").round(3).to_string())


def cluster_diffs_task(scores, task):
    out = {}
    for tk, comp, _, _ in S.COMPARISONS:
        if tk != task:
            continue
        for cl in ("BTI network", "Huazhong"):
            ids = [s for s in S.HEADLINE if S.CLUSTER[s] == cl]
            out[(tk, comp, cl)] = (np.mean([scores[(s, tk, GW)] for s in ids])
                                   - np.mean([scores[(s, tk, comp)] for s in ids]))
    return out


POSTHOC = "POST HOC sensitivity; registered verdict unchanged (docs/ailsa_craig_testA_RESULT_20261206.md)"


def combos(sfx, label, sers, pc, pw):
    """Repair 12-07 (critique H1-H3; logged before running). Each series gets its own grid temperature: all
    13^3 combinations for the 3 BTI series x 13 for WAN14 (Huazhong). For each registered comparison: share of
    combinations in which both clusters keep the registered (observed) direction, worst and best cluster
    differences, and a magnitude companion: share in which both clusters keep it by more than 10 % of the
    comparator's cluster score. Can only weaken the registered result; there are still 2 clusters."""
    C = F.C_LOG
    T = S.T_GRID
    ver = pd.read_csv(SCORED / "verdicts.csv")
    ver = ver[ver["Set"] == label]
    # per-series score at each temperature: (task, model, sid) -> array over T
    sc = {}
    for sid, s in sers.items():
        z = np.log(s["y"] + C)
        for m in COLD:
            sc[("cold", m, sid)] = np.array([shape(z, pc[(sid, m)][i]) for i in range(len(T))])
        for m in WARM:
            sc[("warm", m, sid)] = np.array([warm_err(z, pw[(sid, m)][i]) for i in range(len(T))])
    bti = [x for x in S.HEADLINE if S.CLUSTER[x] == "BTI network"]
    hz = [x for x in S.HEADLINE if S.CLUSTER[x] == "Huazhong"]
    rows = []
    for task, comp, _, _ in S.COMPARISONS:
        r = ver[ver["Comparison"] == f"{GW} vs {comp}"].iloc[0]
        sign = {cl: np.sign(r[f"{cl}: diff (Gwanpua - comparator)"]) for cl in ("BTI network", "Huazhong")}
        # BTI: mean over its series of per-series scores, each at its own temperature
        g = np.array(np.meshgrid(*[sc[(task, GW, x)] for x in bti], indexing="ij")).mean(0).ravel()
        c = np.array(np.meshgrid(*[sc[(task, comp, x)] for x in bti], indexing="ij")).mean(0).ravel()
        d_b = g - c
        big_b = np.abs(d_b) > 0.10 * c
        g_h, c_h = sc[(task, GW, hz[0])], sc[(task, comp, hz[0])]
        d_h = g_h - c_h
        big_h = np.abs(d_h) > 0.10 * c_h
        keep_b, keep_h = np.sign(d_b) == sign["BTI network"], np.sign(d_h) == sign["Huazhong"]
        both = np.outer(keep_b, keep_h)
        both_big = np.outer(keep_b & big_b, keep_h & big_h)
        rows.append({"Set": label, "Task": task, "Comparison": f"{GW} vs {comp}",
                     "Registered direction (BTI, Huazhong)": " / ".join(
                         "Gwanpua lower" if sign[cl] < 0 else "Gwanpua higher" for cl in ("BTI network", "Huazhong")),
                     "Combinations": both.size,
                     "Share keeping registered direction in both clusters": float(both.mean()),
                     "Share keeping it by > 10 % of the comparator in both": float(both_big.mean()),
                     "BTI diff range": f"{d_b.min():.3f} to {d_b.max():.3f}",
                     "Huazhong diff range": f"{d_h.min():.3f} to {d_h.max():.3f}",
                     "Class (pre-set)": "robust" if both.all() else "conditional" if both.any() else "none",
                     "Status": POSTHOC})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / f"sensitivity_temperature_combos{sfx}.csv", index=False)
    with pd.option_context("display.width", 260, "display.max_columns", 20):
        print(out.drop(columns=["Status"]).to_string(index=False))


if __name__ == "__main__":
    main()
