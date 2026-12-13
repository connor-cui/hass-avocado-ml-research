"""Diagnostic metric battery for the Ailsa Craig model on the 6-lab DEVELOPMENT set (test-B step 3, T22).

AI-written (Claude), 2026-12-13, under the student's overnight instruction ("take a ton of evaluation metrics of the
current model ... identify what's going wrong"). Reads saved outputs only; refits nothing; opens no test-B value.

Scope and labels
- Data: the 6-lab leave-one-lab-out (LOLO) outputs of fit tag qss_k15_lw_b6 (results/ailsa_craig_fit/lolo_*_b6_*),
  the step-3 directions table and the fold parameters. The 6-lab set includes the 4 test-A headline series, which were
  scored once in test A (12-05). Using them here is development work for test B and POST HOC with respect to test A;
  nothing here re-scores test A as confirmation.
- Scale: log(y + 0.1), the project's scoring scale (fit_ac.C_LOG).
- All numbers are descriptive. With 6 labs, no p-value below is evidence of a population effect.

Usage: .venv/Scripts/python.exe -I model/ailsa_craig/diagnostics_dev6.py
Writes results/ailsa_craig_diagnostics_dev6/*.csv and summary.md.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
FIT = ROOT / "results" / "ailsa_craig_fit"
S3 = ROOT / "results" / "ailsa_craig_testB_step3" / "T22"
OUT = ROOT / "results" / "ailsa_craig_diagnostics_dev6"
TAG = "qss_k15_lw_b6"
C = 0.1


def md(df, index=False):
    """Markdown table without the optional tabulate dependency."""
    d = df.reset_index() if index else df
    d = d.astype(object).where(pd.notna(d), "")
    head = "| " + " | ".join(map(str, d.columns)) + " |"
    sep = "|" + "---|" * len(d.columns)
    return "\n".join([head, sep] + ["| " + " | ".join(map(str, r)) + " |" for r in d.values])


def L(v):
    return np.log(np.clip(np.asarray(v, float), 0, None) + C)


def load():
    pts = pd.read_csv(FIT / f"lolo_{TAG}_points.csv")
    meta = {s["id"]: s for s in json.loads((S3 / "train_bundle.json").read_text())["series"]}
    pts["stage"] = pts["Series"].map(lambda i: meta[i]["stage"])
    pts["n_series_pts"] = pts.groupby(["Model", "Series"])["t"].transform("size")
    for k in ("Cold", "Warm", "Warm3"):
        pts[f"{k} res"] = L(pts["y"]) - L(pts[f"{k} pred"])
    # phase relative to the observed peak of each series
    def phase(g):
        ip = int(np.argmax(g["y"].values))
        lab = np.where(np.arange(len(g)) < ip, "rise", np.where(np.arange(len(g)) == ip, "peak", "fall"))
        return pd.Series(lab, index=g.index)
    pts["phase"] = pts.groupby(["Model", "Series"], group_keys=False)[["y"]].apply(phase)
    pts["frac_time"] = pts.groupby(["Model", "Series"])["t"].transform(
        lambda t: (t - t.min()) / max(t.max() - t.min(), 1e-9))
    pts["low_signal"] = pts["y"] < 1.0
    return pts, meta


def block(g, k="Cold"):
    r = g[f"{k} res"].dropna()
    if r.empty:
        return {}
    y, yh = L(g.loc[r.index, "y"]), L(g.loc[r.index, f"{k} pred"])
    out = {"n": len(r), "log_rmse": float(np.sqrt(np.mean(r ** 2))), "bias_obs_minus_pred": float(r.mean()),
           "mae_log": float(np.mean(np.abs(r))), "medae_log": float(np.median(np.abs(r))),
           "max_abs_log": float(np.max(np.abs(r))),
           "frac_over_x2": float(np.mean(np.abs(r) > np.log(2))), "frac_over_x3": float(np.mean(np.abs(r) > np.log(3))),
           "r2_log": float(1 - np.sum(r ** 2) / np.sum((y - y.mean()) ** 2)) if len(r) > 2 and np.var(y) > 0 else np.nan,
           "spearman": float(stats.spearmanr(y, yh).statistic) if len(r) > 2 and np.ptp(yh) > 0 else np.nan}
    if k == "Cold" and g["Cold PIT"].notna().any():
        pit = g["Cold PIT"].dropna().values
        out.update({"crps_mean": float(g["Cold CRPS"].mean()), "pit_mean": float(pit.mean()),
                    "pit_var": float(pit.var()), "pit_ks": float(stats.kstest(pit, "uniform").statistic),
                    "cov50": float(np.mean((pit > .25) & (pit < .75))), "cov80": float(np.mean((pit > .1) & (pit < .9))),
                    "cov90": float(np.mean((pit > .05) & (pit < .95))),
                    "frac_pit_below_05": float(np.mean(pit < .05)), "frac_pit_above_95": float(np.mean(pit > .95))})
    return out


def table(pts, by, k="Cold"):
    rows = []
    for key, g in pts.groupby(by, observed=True):
        key = key if isinstance(key, tuple) else (key,)
        b = block(g, k)
        if b:
            rows.append(dict(zip(by, key), **b))
    return pd.DataFrame(rows)


def per_series_shape(pts):
    rows = []
    for (m, s), g in pts.groupby(["Model", "Series"]):
        g = g.sort_values("t")
        y, yh = g["y"].values, g["Cold pred"].values
        if np.isnan(yh).all():
            continue
        r = L(y) - L(yh)
        ipo, ipp = int(np.argmax(y)), int(np.nanargmax(yh))
        dw = float(np.sum(np.diff(r) ** 2) / np.sum(r ** 2)) if len(r) > 2 and np.sum(r ** 2) > 0 else np.nan
        ac1 = float(np.corrcoef(r[:-1], r[1:])[0, 1]) if len(r) > 3 and np.std(r[:-1]) > 0 and np.std(r[1:]) > 0 else np.nan
        t = g["t"].values
        auc_o, auc_p = np.trapezoid(y, t), np.trapezoid(yh, t)
        runs = 1 + int(np.sum(np.sign(r[1:]) != np.sign(r[:-1])))
        rows.append({"Model": m, "Series": s, "lab": g["Held-out lab"].iloc[0], "temp": g["Temp"].iloc[0],
                     "stage": g["stage"].iloc[0], "n": len(g), "log_rmse": float(np.sqrt(np.mean(r ** 2))),
                     "bias": float(r.mean()), "peak_day_obs": float(t[ipo]), "peak_day_pred": float(t[ipp]),
                     "peak_day_err": float(t[ipp] - t[ipo]), "peak_obs_interior": 0 < ipo < len(t) - 1,
                     "log_peak_ratio_pred_over_obs": float(np.log((yh[ipp] + C) / (y[ipo] + C))),
                     "log_auc_ratio": float(np.log((auc_p + 1e-6) / (auc_o + 1e-6))),
                     "first_point_log_res": float(r[0]), "last_point_log_res": float(r[-1]),
                     "durbin_watson": dw, "lag1_autocorr": ac1, "sign_runs": runs,
                     "frac_pos_res": float(np.mean(r > 0)),
                     "rise_slope_obs": float(np.polyfit(t[:ipo + 1], L(y[:ipo + 1]), 1)[0]) if ipo >= 1 else np.nan,
                     "rise_slope_pred": float(np.polyfit(t[:ipo + 1], L(yh[:ipo + 1]), 1)[0]) if ipo >= 1 else np.nan,
                     "fall_slope_obs": float(np.polyfit(t[ipo:], L(y[ipo:]), 1)[0]) if len(t) - ipo >= 2 else np.nan,
                     "fall_slope_pred": float(np.polyfit(t[ipo:], L(yh[ipo:]), 1)[0]) if len(t) - ipo >= 2 else np.nan})
    return pd.DataFrame(rows)


def skill(lab_tab, ref):
    piv = lab_tab.pivot(index="Held-out lab", columns="Model", values="log_rmse")
    out = (1 - piv.div(piv[ref], axis=0)).add_prefix(f"skill_vs_{ref}: ")
    return out


def paired(pts, a, b, k="Cold"):
    """Per-lab mean squared log error difference a - b, sign test and exact sign-flip test over labs."""
    la = pts[pts.Model == a].groupby("Held-out lab")[f"{k} res"].apply(lambda r: np.mean(r ** 2))
    lb = pts[pts.Model == b].groupby("Held-out lab")[f"{k} res"].apply(lambda r: np.mean(r ** 2))
    d = (la - lb).dropna()
    if d.empty:
        return {}
    n = len(d)
    signs = np.array(np.meshgrid(*[[1, -1]] * n)).reshape(n, -1).T
    flip = np.mean(np.abs((signs * d.values).mean(1)) >= abs(d.mean()) - 1e-12)
    return {"a": a, "b": b, "task": k, "labs": n, "mean_d_mse": float(d.mean()), "a_wins": int((d < 0).sum()),
            "b_wins": int((d > 0).sum()), "sign_flip_p_two_sided": float(flip),
            "per_lab": "; ".join(f"{i}:{v:+.3f}" for i, v in d.items())}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pts, meta = load()
    written = []

    def save(df, name):
        df.to_csv(OUT / name, index=False)
        written.append(name)

    for k in ("Cold", "Warm", "Warm3"):
        save(table(pts, ["Model"], k), f"overall_{k.lower()}.csv")
    labt = table(pts, ["Model", "Held-out lab"])
    save(labt, "by_lab_cold.csv")
    save(table(pts, ["Model", "Held-out lab"], "Warm"), "by_lab_warm.csv")
    for by in (["Temp"], ["stage"], ["phase"], ["low_signal"], ["Series"]):
        save(table(pts, ["Model"] + by), f"by_{by[0].lower()}_cold.csv")
    pts["time_bin"] = pd.cut(pts["frac_time"], [-0.01, .25, .5, .75, 1.0], labels=["q1", "q2", "q3", "q4"])
    save(table(pts, ["Model", "time_bin"]), "by_time_quarter_cold.csv")
    shp = per_series_shape(pts)
    save(shp, "per_series_shape_cold.csv")
    sk = pd.concat([skill(labt, "Naive"), skill(labt, "Template (shift+scale)")], axis=1).reset_index()
    save(sk, "skill_by_lab_cold.csv")
    models = sorted(pts.Model.unique())
    pr = [paired(pts, a, b, k) for k in ("Cold", "Warm") for a in models for b in models if a < b]
    save(pd.DataFrame([p for p in pr if p]), "paired_lab_tests.csv")
    # heteroscedasticity: |residual| vs observed level
    het = []
    for m, g in pts.groupby("Model"):
        g = g.dropna(subset=["Cold res"])
        if len(g) > 5:
            het.append({"Model": m, "spearman_absres_vs_logy": float(stats.spearmanr(L(g.y), np.abs(g["Cold res"])).statistic),
                        "spearman_res_vs_logy": float(stats.spearmanr(L(g.y), g["Cold res"]).statistic),
                        "spearman_res_vs_t": float(stats.spearmanr(g.t, g["Cold res"]).statistic)})
    save(pd.DataFrame(het), "residual_structure_cold.csv")
    # warm-start benefit per lab
    wb = labt.merge(table(pts, ["Model", "Held-out lab"], "Warm")[["Model", "Held-out lab", "log_rmse"]],
                    on=["Model", "Held-out lab"], suffixes=("_cold", "_warm"))
    wb["warm_minus_cold"] = wb["log_rmse_warm"] - wb["log_rmse_cold"]
    save(wb[["Model", "Held-out lab", "log_rmse_cold", "log_rmse_warm", "warm_minus_cold"]], "warm_benefit.csv")
    # fold parameter stability
    fp = pd.read_csv(FIT / f"lolo_{TAG}_fold_parameters.csv")
    num = fp.drop(columns=["Held-out lab"]).select_dtypes("number")
    stab = pd.DataFrame({"mean": num.mean(), "sd": num.std(), "cv": num.std() / num.mean().abs(),
                         "min": num.min(), "max": num.max(), "range_over_mean": (num.max() - num.min()) / num.mean().abs()})
    save(stab.reset_index().rename(columns={"index": "parameter"}), "fold_parameter_stability.csv")
    # step-3 directions (all comparators, test-score LOLO)
    d = pd.read_csv(S3 / "lolo_directions.csv")
    dsum = d.groupby(["Task", "Model"])["Score"].agg(["mean", "median", "min", "max", "count"]).reset_index()
    save(dsum, "directions_all_comparators.csv")
    rank = d.assign(rank=d.groupby(["Held-out lab", "Series", "Task"])["Score"].rank()).groupby(["Task", "Model"])[
        "rank"].agg(["mean", lambda r: int((r == 1).sum())]).reset_index().rename(columns={"<lambda_0>": "n_best"})
    save(rank, "directions_rank.csv")

    # ---------- summary
    ov = table(pts, ["Model"])
    g2 = "Mechanistic v2"
    lines = ["# Ailsa Craig diagnostic battery (6-lab development set, T22)", "",
             "AI-written (Claude), 2026-12-13. Development data only; descriptive; 6 labs. The 4 test-A headline series",
             "are part of this set (post hoc with respect to test A). Source: `model/ailsa_craig/diagnostics_dev6.py`.", "",
             f"Files: {', '.join('`' + w + '`' for w in written)}.", "", "## Overall (cold start, LOLO)", "",
             md(ov.round(3)), "", "## Gwanpua v2 by lab (cold)", "",
             md(labt[labt.Model == g2].round(3)), "",
             "## Gwanpua v2 by phase / temperature / stage / time quarter (cold)", ""]
    for nm in ("by_phase_cold.csv", "by_temp_cold.csv", "by_stage_cold.csv", "by_time_quarter_cold.csv",
               "by_low_signal_cold.csv"):
        t = pd.read_csv(OUT / nm)
        lines += [f"### {nm}", "", md(t[t.Model == g2].round(3)), ""]
    lines += ["## Per-series shape (Gwanpua v2, cold)", "", md(shp[shp.Model == g2].round(3)), "",
              "## Residual structure", "", md(pd.DataFrame(het).round(3)), "",
              "## Fold parameter stability", "", md(stab.round(4), index=True), "",
              "## Directions (step-3 LOLO test scores, all comparators)", "", md(dsum.round(3)), "",
              "## Paired lab tests involving Gwanpua v2", "",
              md(pd.DataFrame([p for p in pr if p and g2 in (p["a"], p["b"])]).round(3)), ""]
    (OUT / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:40]))


if __name__ == "__main__":
    main()
