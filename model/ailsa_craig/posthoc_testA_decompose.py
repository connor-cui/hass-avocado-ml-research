"""POST HOC decomposition of the test-A cold result (2026-12-06; logged in the deviations log before running).

AI-written code (Claude). Reads only the saved, unchanged scored outputs in results/ailsa_craig_testA/scored/
(series_scores_{x4,scr}.csv, development_shape_scores.csv); refits nothing and cannot change the registered
verdict. Question: did Gwanpua win cold start through real timing skill, or because the averaged baselines lost
their shape skill on test A?

The naive cold forecast is a constant, so after centring its shape score equals the spread of each observed curve
(the "flat-line error"). Shape skill = 1 - (model shape score / naive shape score): 0 = no better than flat,
1 = perfect shape, negative = worse than flat. Also tabulated: the reported peak-day error (t25 days) and log peak
ratio, and a split by start stage (MG = mature-green time origin; BR+ = breaker time origin).
Outputs: results/ailsa_craig_testA/posthoc/cold_skill_by_series_{x4,scr}.csv, cold_skill_summary.csv.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SC = ROOT / "results" / "ailsa_craig_testA" / "scored"
OUT = ROOT / "results" / "ailsa_craig_testA" / "posthoc"
STAGE = {"BAR12-F4B-AC": "MG", "CHY24-F1F-30H": "BR+", "GAR24-F4B-C": "BR+", "WAN14-F5B-AC": "BR+"}
SECONDARY = {"CHY24-F1F-20H", "CHY24-F1F-15H"}


def series_table(sfx):
    s = pd.read_csv(SC / f"series_scores{sfx}.csv")
    c = s[s["Task"] == "cold"].copy()
    flat = c[c["Model"] == "Naive"].set_index("Series")["Shape score"]
    c["Flat-line error"] = c["Series"].map(flat)
    c["Shape skill vs flat"] = 1 - c["Shape score"] / c["Flat-line error"]
    c["Start stage"] = c["Series"].map(STAGE).fillna("secondary")
    c.loc[c["Series"].isin(SECONDARY), "Start stage"] = "secondary"
    c["Abs peak-day error (d)"] = c["Peak-day error t25 d (reported only)"].abs()
    keep = ["Series", "Cluster", "Start stage", "Model", "Shape score", "Flat-line error", "Shape skill vs flat",
            "Peak-day error t25 d (reported only)", "Abs peak-day error (d)", "Log peak ratio (reported only)",
            "Absolute log-RMSE", "Points scored"]
    return c[keep].sort_values(["Series", "Shape score"])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dev = pd.read_csv(SC / "development_shape_scores.csv").set_index("Set")
    summ = []
    for sfx, label in (("_x4", "4-lab (primary)"), ("_scr", "5-lab (sensitivity)")):
        t = series_table(sfx)
        t.to_csv(OUT / f"cold_skill_by_series{sfx}.csv", index=False)
        head = t[t["Start stage"] != "secondary"]
        # cluster level: mean over series of the cluster (as in the protocol), skill from cluster means
        cl = head.groupby(["Cluster", "Model"])[["Shape score", "Flat-line error"]].mean()
        cl["Shape skill vs flat"] = 1 - cl["Shape score"] / cl["Flat-line error"]
        for (cluster, model), r in cl.iterrows():
            summ.append({"Set": label, "Level": f"test A cluster: {cluster}", "Model": model,
                         "Shape score": r["Shape score"], "Shape skill vs flat": r["Shape skill vs flat"]})
        for stage, g in head.groupby("Start stage"):
            for model, gm in g.groupby("Model"):
                summ.append({"Set": label, "Level": f"test A start stage {stage} (n={gm['Series'].nunique()} series)",
                             "Model": model, "Shape score": gm["Shape score"].mean(),
                             "Shape skill vs flat": 1 - gm["Shape score"].mean() / gm["Flat-line error"].mean(),
                             "Mean abs peak-day error (d)": gm["Abs peak-day error (d)"].mean(),
                             "Mean log peak ratio": gm["Log peak ratio (reported only)"].mean()})
        d = dev.loc[label]
        for model, v in d.items():
            summ.append({"Set": label, "Level": "development LOLO (mean per lab)", "Model": model,
                         "Shape score": v, "Shape skill vs flat": 1 - v / d["Naive"]})
    summ = pd.DataFrame(summ)
    summ.to_csv(OUT / "cold_skill_summary.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 200, "display.max_colwidth", 45):
        print(summ.round(3).to_string(index=False))
        t = series_table("_x4")
        print(t[["Series", "Start stage", "Model", "Shape skill vs flat", "Peak-day error t25 d (reported only)",
                 "Log peak ratio (reported only)"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
