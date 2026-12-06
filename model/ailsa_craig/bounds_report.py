"""Parameters at their bounds in every saved LOLO fold and full fit (2026-12-06, code audit item 8).

AI-written code (Claude). least_squares' active_mask was discarded, so degenerate folds (for example the ripe
GAM20 fold, lag k_lag near 50, basal p_basal at 1e-8) were found only by hand. This reads the saved fold
parameter tables of the current development set and flags any free shared parameter within 1 % (on the log
scale, 0.01) of a bound. An extension is marked "degenerate" when its own parameter sits at a bound in at least
half of the folds; its verdict should then be read as a boundary result (Self & Liang 1987).
Output: results/ailsa_craig_fit/bounds_report{suffix}.csv. Read-only on fits.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402

TOL = 0.01


def free_params(opts):
    names = [k for k in F.SHARED if k not in (opts.get("fixed") or {})]
    if opts.get("free_ea"):
        names.append("Ea_clim")
    if opts.get("ext"):
        names.append(F.EXT_PARAM[opts["ext"]])
    return names


def main():
    rows = []
    for fp in sorted(F.OUT.glob(f"lolo_*{F.RUN_SUFFIX}_fold_parameters.csv")):
        tag = fp.name[len("lolo_"):-len("_fold_parameters.csv")]
        meta = F.OUT / f"fit_{tag}.json"
        if not meta.exists():
            continue
        opts = json.loads(meta.read_text()).get("options") or {}
        d = pd.read_csv(fp)
        for _, r in d.iterrows():
            for k in free_params(opts):
                if k not in d.columns or pd.isna(r[k]):
                    continue
                i = F.SHARED_ALL.index(k)
                lv = np.log(float(r[k]))
                side = "lower" if lv - F.LOG_LO[i] < TOL else "upper" if F.LOG_HI[i] - lv < TOL else ""
                rows.append({"Tag": tag, "Extension": opts.get("ext") or ("Ea free" if opts.get("free_ea") else ""),
                             "Held-out lab": r["Held-out lab"], "Parameter": k, "Value": float(r[k]),
                             "At bound": side})
    out = pd.DataFrame(rows)
    if out.empty:
        print("no fold parameter files for", F.DEV_SET_ID)
        return
    own = out[(out["Extension"] != "") & out.apply(lambda r: r["Parameter"] == F.EXT_PARAM.get(r["Extension"],
                                                    "Ea_clim"), axis=1)]
    deg = own.groupby("Tag")["At bound"].apply(lambda s: (s != "").mean() >= 0.5)
    out["Extension degenerate (own parameter at bound in >= half the folds)"] = out["Tag"].map(deg).astype("boolean").fillna(False).astype(bool)
    out.insert(0, "Development set", F.DEV_SET_ID)
    out.to_csv(F.OUT / f"bounds_report{F.RUN_SUFFIX}.csv", index=False)
    hits = out[out["At bound"] != ""]
    print(hits[["Tag", "Held-out lab", "Parameter", "Value", "At bound"]].to_string(index=False))
    print("\ndegenerate extensions:", sorted(deg[deg].index))


if __name__ == "__main__":
    main()
