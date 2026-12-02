"""H1 endpoint and decision (h1_protocol.json + amendment 1).  python h1_test.py -> results/h1_result.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".venv" / "Lib" / "site-packages"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
FROZEN = json.loads((HERE / "frozen_predictions.json").read_text())
INTERVALS = {c: [FROZEN["monte_carlo"][c]["ratio_T10_over_T20"]["hue_half_day"][k] for k in ("q05", "q95")]
             for c in FROZEN["monte_carlo"]}


def stage5_first_day():
    import importlib.util
    tdir = ROOT / "model" / "hass_thermal_time"
    for name, f in (("xlsx", "xlsx.py"), ("xavier_data", "data.py")):
        spec = importlib.util.spec_from_file_location(name, tdir / f)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    fd = sys.modules["xavier_data"].fruit_days()
    fd["t"] = fd.day - 1
    first5 = fd[fd.score >= 5].groupby("fruit").t.min()
    return first5


def fruit_day_hue():
    ph = pd.read_csv(OUT / "photo_hue.csv")
    ph = ph[ph.hue.notna()]
    ph["fruit"] = ph.group + "-" + ph["sample"].astype(str)
    ph["t"] = ph.day - 1                                   # file day 1 = storage day 0
    return ph.groupby(["fruit", "group", "t"], as_index=False).hue.mean()


def intervals(fdh, h_mid):
    rows = []
    for f, g in fdh.groupby("fruit"):
        g = g.sort_values("t")
        t, h = g.t.to_numpy(float), g.hue.to_numpy(float)
        below = np.flatnonzero(h <= h_mid)
        if below.size == 0:
            rows.append(dict(fruit=f, group=g.group.iloc[0], L=float(t[-1]), R=np.inf))
            continue
        j = int(below[0])
        if j == 0:
            rows.append(dict(fruit=f, group=g.group.iloc[0], L=0.0 if t[0] > 0 else 0.0, R=float(t[0]),
                             left_censored=t[0] > 0))
            continue
        L, R = float(t[j - 1]), float(t[j])
        if R - L == 1.0:                                   # consecutive days: interpolate (exact point)
            x = L + (h[j - 1] - h_mid) / (h[j - 1] - h[j]) * (R - L)
            rows.append(dict(fruit=f, group=g.group.iloc[0], L=x, R=x))
        else:
            rows.append(dict(fruit=f, group=g.group.iloc[0], L=L, R=R))
    return pd.DataFrame(rows)


def turnbull_median(L, R, iters=2000):
    """Turnbull self-consistency NPMLE for interval-censored times. Support = finite right endpoints and
    exact times, plus a point at +inf that carries the mass of fruit never observed crossing."""
    L, R = np.asarray(L, float), np.asarray(R, float)
    exact = L == R
    support = np.unique(np.r_[R[np.isfinite(R)], L[exact]])
    support = np.r_[support, np.inf]
    A = np.zeros((len(L), len(support)))
    for i in range(len(L)):
        A[i] = (support == L[i]) if exact[i] else ((support > L[i]) & (support <= R[i]))
    p = np.full(len(support), 1.0 / len(support))
    for _ in range(iters):
        w = (A * p / (A @ p)[:, None]).sum(0)
        p_new = w / len(L)
        if np.max(np.abs(p_new - p)) < 1e-10:
            p = p_new
            break
        p = p_new
    cdf = np.cumsum(p)
    k = np.flatnonzero(cdf >= 0.5)
    return float(support[k[0]]) if k.size else np.nan


def main():
    fdh = fruit_day_hue()
    first5 = stage5_first_day()
    day0 = fdh[fdh.t == 0].hue
    h5 = fdh.merge(first5.rename("t5").reset_index(), on="fruit")
    h5 = h5[h5.t == h5.t5].hue
    h_mid = float((np.median(day0) + np.median(h5)) / 2)
    iv = intervals(fdh, h_mid)
    med = {g: turnbull_median(d.L, d.R) for g, d in iv.groupby("group")}
    ratio = med["T10"] / med["T20"]
    rng = np.random.default_rng(2026)
    boots = []
    by = {g: d.reset_index(drop=True) for g, d in iv.groupby("group")}
    for _ in range(2000):
        s = {}
        for g, d in by.items():
            idx = rng.integers(0, len(d), len(d))
            s[g] = turnbull_median(d.L.to_numpy()[idx], d.R.to_numpy()[idx], iters=500)
        boots.append(s["T10"] / s["T20"])
    boots = np.array(boots)
    ci = [float(np.nanquantile(boots, 0.05)), float(np.nanquantile(boots, 0.95))]
    decision = {}
    for c, (lo, hi) in INTERVALS.items():
        overlap = ci[1] >= lo and ci[0] <= hi
        decision[c] = dict(frozen_90=[lo, hi], verdict="consistent" if overlap else "FALSIFIED")
    counts = iv.assign(kind=np.select([~np.isfinite(iv.R), iv.L == iv.R, iv.get("left_censored", False) == True],
                                      ["right-censored", "exact (interpolated)", "left-censored"], "interval")) \
               .groupby(["group", "kind"]).size().to_dict()
    res = dict(h_mid_deg=h_mid, day0_median_hue=float(np.median(day0)), stage5_median_hue=float(np.median(h5)),
               turnbull_median_half_time_days=med, ratio_T10_over_T20=ratio, ratio_boot90=ci,
               decision=decision, interval_counts={f"{k[0]}|{k[1]}": int(v) for k, v in counts.items()},
               n_fruit=iv.groupby("group").size().to_dict(),
               context_stage3_ratio_known_beforehand=2.5)
    OUT.mkdir(exist_ok=True)
    iv.to_csv(OUT / "h1_half_time_intervals.csv", index=False)
    (OUT / "h1_result.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
