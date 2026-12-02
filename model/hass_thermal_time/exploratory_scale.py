"""EXPLORATORY (post-review, after results were seen): what does the temperature scale factor alone do?

The review showed that in S1/S2 every model reduces to (training median) x (constant), and that the
calendar-day eligibility window truncates fast 20 C fruit but not 10 C fruit. Here every fruit with an
observed event is scored (no eligibility window), using only the training median scaled by:
1 (blind), the frozen central ratio 2.79, the frozen Monte Carlo median 2.63, the hue ratio 3.35, and
the ratio implied by the paper's summary slopes (4.390 / 2.116 = 2.07, known before freezing).
Also reports concordance (Harrell's C among fruit with observed events) for the S3 models saved in scores.csv.
"""
import json

import numpy as np
import pandas as pd

import run as R


def main():
    df = R.fruit_table()
    factors = {"blind (x1)": 1.0, "frozen central (2.79)": R.RATIO_10_20, "frozen MC median (2.63)": 2.63,
               "hue (3.35)": 3.35, "paper-summary slopes (2.07)": 4.390 / 2.116}
    rows = []
    rng = np.random.default_rng(3)
    for split, trg, teg, up in (("S1", "T20", "T10", True), ("S2", "T10", "T20", False)):
        for ev in ("T3", "T5"):
            tr = df[df.group == trg].dropna(subset=[ev])
            te = df[df.group == teg].dropna(subset=[ev])
            med = float(np.median(tr[ev]))
            obs = te[ev].to_numpy(float)
            for name, f in factors.items():
                pred = med * (f if up else 1 / f)
                err = np.abs(pred - obs)
                bs = [rng.choice(err, len(err)).mean() for _ in range(1000)]
                rows.append(dict(split=split, event=ev, factor=name, n=len(te), mae=float(err.mean()),
                                 ci95_low=float(np.quantile(bs, .025)), ci95_high=float(np.quantile(bs, .975)),
                                 relative_mae=float((err / obs).mean())))
    out = pd.DataFrame(rows)
    sc = pd.read_csv(R.OUT / "scores.csv")
    conc = []
    for (split, ev, model), g in sc.groupby(["split", "event", "model"]):
        p, t = g.pred.to_numpy(), g.obs.to_numpy()
        conc.append(dict(split=split, event=ev, model=model,
                         c_index_observed_only=R.c_index(p, t, np.ones(len(t), bool))))
    out.to_csv(R.OUT / "exploratory_scale_factor.csv", index=False)
    pd.DataFrame(conc).to_csv(R.OUT / "c_index.csv", index=False)
    print(out.round(2).to_string())
    print(pd.DataFrame(conc).pivot_table(index="model", columns=["split", "event"], values="c_index_observed_only").round(2).to_string())


if __name__ == "__main__":
    main()
