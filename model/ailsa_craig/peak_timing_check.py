"""External plausibility check (2026-12-05): days from breaker to the ethylene peak, model vs other sources.

AI-written code (Claude). Uses the sources that are NOT in the fitting set or locked test A, as an
independent check, never as fitting data. Rules fixed before looking at the result:
  * Eligible: Ailsa Craig series whose day axis is "days after breaker" (on-vine or detached), not a
    duplicate, not in the development set, not in test A, and whose highest value is not at the first or
    last day point (the peak is bracketed). Every eligible series is used, however noisy it looks.
  * Observed peak day = day of the highest value (coarse: most series sample only a few days).
  * Model breaker = first time the predicted rate reaches 25 % of its peak (sensitivities 10 % and 50 %),
    because the climacteric rise starts at about breaker. Model peak - breaker is computed from the
    full-data fit at 20 and 25 C for every development-set f0 (the result barely depends on f0).
Caveats: most sources are on-vine at unstated greenhouse/room temperature, so this is a plausibility
check only, not validation.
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
from model.ailsa_craig import synthetic_ac as SY  # noqa: E402

TEST_A = ("BAR12", "GAR24", "WAN14", "CHY24")


def observed():
    d = pd.read_csv(F.DATA, encoding="utf-8-sig")
    dup = set(pd.read_csv(ROOT / "data/experimental/ailsa_craig/duplicates.csv").iloc[:, 0].astype(str))
    rows = []
    for sid, g in d.groupby("Dataset ID", sort=False):
        origin = str(g["Time Origin"].iloc[0]).lower()
        if not (origin.startswith("days after breaker") or origin.startswith("days post breaker")):
            continue
        if sid in F.DEV_SERIES_PRE_SCREEN or sid.split("-")[0] in TEST_A or sid in dup:
            continue
        t = pd.to_numeric(g["Time (days)"], errors="coerce")
        y = pd.to_numeric(g[F.ETH], errors="coerce")
        ok = t.notna() & y.notna()
        t, y = t[ok].to_numpy(), y[ok].to_numpy()
        if len(t) < 3:
            continue
        o = np.argsort(t)
        t, y = t[o], y[o]
        j = int(np.argmax(y))
        rows.append({"Series": sid, "Days": list(t), "Peak day after breaker": float(t[j]),
                     "Bracketed": 0 < j < len(t) - 1, "Applicability": str(g["Applicability"].iloc[0])[:80]})
    return pd.DataFrame(rows)


def model_gaps():
    meta = json.loads((F.OUT / f"fit_{SY.TAG}.json").read_text())
    prob = SY.problem()
    tt = np.arange(0, 40.0001, 0.05)
    out = []
    for temp in (20.0, 25.0):
        for sid, f0 in meta["f0"].items():
            y = prob.predict(meta["shared"], f0, 0.0, {"temp": temp, "t": tt}, times=tt)
            jp = int(np.argmax(y))
            for frac in (0.10, 0.25, 0.50):
                jb = int(np.argmax(y[:jp + 1] >= frac * y[jp]))
                if jb == 0 and y[0] >= frac * y[jp]:
                    continue                                   # already past breaker at t = 0
                out.append({"Temp": temp, "f0 of": sid, "Breaker threshold": frac,
                            "Model peak - breaker (d)": tt[jp] - tt[jb]})
    return pd.DataFrame(out)


def main():
    obs = observed()
    obs.to_csv(F.OUT / f"peak_timing_observed{F.RUN_SUFFIX}.csv", index=False)
    mod = model_gaps()
    mod.to_csv(F.OUT / f"peak_timing_model{F.RUN_SUFFIX}.csv", index=False)
    used = obs[obs["Bracketed"]]
    print(used[["Series", "Peak day after breaker", "Days"]].to_string(index=False))
    print(f"\nEligible {len(obs)}, bracketed {len(used)}; observed peak day: median "
          f"{used['Peak day after breaker'].median():g}, IQR {used['Peak day after breaker'].quantile(.25):g}-"
          f"{used['Peak day after breaker'].quantile(.75):g}")
    print(mod.groupby(["Temp", "Breaker threshold"])["Model peak - breaker (d)"].agg(["median", "min", "max"]).round(2))


if __name__ == "__main__":
    main()
