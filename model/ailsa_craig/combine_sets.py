"""Join the 4-lab (primary, _x4) and 5-lab (sensitivity, _scr) verdicts (2026-12-06, code audit item 9).

AI-written code (Claude). The plan says a method "works on development folds" only if it meets the rule in
both sets. The two sets share four labs, so agreement is NOT replication: it is labelled "robust to including
ITO21" (research review, evaluation design). Reads stage4/stage5 decisions and effect reports of both sets;
writes results/ailsa_craig_fit/dev_sets_combined_{decisions,effects}.csv. Missing inputs raise.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "ailsa_craig_fit"
SETS = {"_x4": "4-lab (primary)", "_scr": "5-lab (sensitivity)"}


def read(name):
    p = OUT / name
    if not p.exists():
        raise FileNotFoundError(f"missing {p}; run both development sets first")
    return pd.read_csv(p)


def both(frames, key, cols):
    a, b = frames["_x4"], frames["_scr"]
    m = a[key + cols].merge(b[key + cols], on=key, how="outer", suffixes=(" [x4]", " [scr]"))
    return m


def main():
    dec = {}
    for sfx in SETS:
        d = pd.concat([read(f"stage4{sfx}_decisions.csv").assign(Stage="stage4"),
                       read(f"stage5{sfx}_decisions.csv").assign(Stage="stage5")], ignore_index=True)
        dec[sfx] = d.drop_duplicates(["Stage", "Comparison"])
    m = both(dec, ["Stage", "Comparison"], ["Child mean", "Labs improved", "Effect criteria met", "Verdict", "Caveat"])

    def label(r):
        x, s = r.get("Verdict [x4]"), r.get("Verdict [scr]")
        if pd.isna(x) or pd.isna(s):
            return "in one set only"
        # second critique (reviewer A, 2026-12-06): leaky or uninformative rows never count as working
        cav = f"{r.get('Caveat [x4]', '')} {r.get('Caveat [scr]', '')}"
        if str(x).startswith("PROVISIONAL") or str(s).startswith("PROVISIONAL") or "second-order leak" in cav:
            return "provisional: second-order leak (does not count)"
        if "uninformative in this set" in cav and (str(x).startswith("WORKS") or str(s).startswith("WORKS")):
            return "uninformative in one set (does not count)"
        if str(x).startswith("WORKS") and str(s).startswith("WORKS"):
            return "works in both (robust to including ITO21 at an assumed 25 C; not a replication)"
        if r["Effect criteria met [x4]"] is True and r["Effect criteria met [scr]"] is True:
            return "effect met in both; see verdicts"
        if str(x).startswith("WORKS") or str(s).startswith("WORKS"):
            return "works in one set only (does not count)"
        return "does not work"
    m["Combined"] = m.apply(label, axis=1)
    m.to_csv(OUT / "dev_sets_combined_decisions.csv", index=False)
    eff = {sfx: read(f"effect_report{sfx}.csv") for sfx in SETS}
    e = both(eff, ["Task", "Model"], ["Role", "Hardest baseline", "Candidate mean", "Mean gain", "Labs improved",
                                      "Bayesian verdict"])
    e.to_csv(OUT / "dev_sets_combined_effects.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70)
    print(m[["Stage", "Comparison", "Verdict [x4]", "Verdict [scr]", "Combined"]].to_string(index=False))


if __name__ == "__main__":
    main()
