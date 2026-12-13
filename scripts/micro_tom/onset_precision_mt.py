"""How accurate must an onset (harvest-maturity) measure be? (exploratory; design and corrections in the deviations
log, 2026-12-13). Each method's own onset parameter is set so its peak day equals the observed peak day plus an
error e ~ N(0, s^2): SITAR's time shift (template evaluated without fill), the model's cold-start gap (through its
peak-day-against-gap curve; kinetics fixed). Expected shape score over draws.

    python -I scripts/micro_tom/onset_precision_mt.py --tag lolo_primary_mt
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "micro_tom"))
from form_compare_mt import shifted  # noqa: E402
from oracle_f0_mt import GAPS, model_peak  # noqa: E402
from oracle_onset_mt import peak_day  # noqa: E402
from model.micro_tom import diagnostics_mt as D  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"
SEED = 20261211
SDS = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0]


def gap_for_peak(gaps, peaks, target):
    """Gap whose model peak day is the target, by interpolation on the monotone part; clipped at the ends."""
    ok = np.isfinite(peaks)
    g, pk = gaps[ok], peaks[ok]
    order = np.argsort(pk, kind="stable")
    pk, g = pk[order], g[order]
    pk, idx = np.unique(pk, return_index=True)
    g = g[idx]
    clipped = target < pk[0] or target > pk[-1]
    return float(np.exp(np.interp(target, pk, np.log(g)))), clipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    ap.add_argument("--draws", type=int, default=200)
    a = ap.parse_args()
    rng = np.random.default_rng(SEED)
    series_all = F.load_series(sets_mt.SETS["primary"])
    by_id = {s["id"]: s for s in series_all}
    rows = []
    for p in sorted(OUT.glob(f"lolo_{a.tag}_P*.json")):
        fold = json.loads(p.read_text())
        prob, x = D.rebuild(fold, series_all)
        shared, _, _ = prob.unpack(x)
        train = [s for s in series_all if s["id"] in fold["train"]]
        trax = E.with_axis(train)
        sit = E.fit_sitar_rule(trax)
        for sid in fold["test"]:
            ser = by_id[sid]
            frows = [r for r in fold["rows"] if r["series"] == sid]
            r = frows[len(frows) // 2]
            T, gap0 = r["T"], r["pooled_gap"]
            y, c = ser["y"], ser["c"]
            obs_peak = float(ser["t"][int(np.argmax(y))])
            t_max = float(ser["t"].max())
            peaks = np.array([model_peak(prob, shared, g, ser, T, t_max) for g in GAPS])
            sbase = shifted(lambda s2, T_: E.sitar_cold(sit, trax, s2, T_)[0], ser, T, allow_negative=True)
            s_sh = obs_peak - peak_day(sbase, t_max)
            m_cold = E.shape(y, E.mech_cold(prob, shared, gap0, ser, T), c)
            s_cold = E.shape(y, sbase(ser["t"]), c)
            flat = E.naive_shape(y, c)
            for sd in SDS:
                e = rng.normal(0.0, sd, a.draws) if sd > 0 else np.zeros(1)
                mv, sv, clip = [], [], 0
                for ei in e:
                    g, cl = gap_for_peak(GAPS, peaks, obs_peak + ei)
                    clip += int(cl)
                    mv.append(E.shape(y, E.mech_cold(prob, shared, g, ser, T), c))
                    sv.append(E.shape(y, sbase(ser["t"] - s_sh - ei), c))
                mv, sv = np.array(mv), np.array(sv)
                rows.append({"held": fold["held"], "series": sid, "sd_days": sd, "flat": flat,
                             "model": float(np.nanmean(mv)), "sitar": float(np.nanmean(sv)),
                             "model_failed": int(np.sum(~np.isfinite(mv))), "sitar_failed": int(np.sum(~np.isfinite(sv))),
                             "model_clipped": clip, "model_cold": m_cold, "sitar_cold": s_cold})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"onset_precision_{a.tag}.csv", index=False)
    cols = ["model", "sitar", "flat", "model_cold", "sitar_cold"]
    lab = df.groupby(["sd_days", "held"])[cols].mean()
    summ = lab.groupby("sd_days").mean()
    summ["model_minus_sitar"] = summ["model"] - summ["sitar"]
    summ["n_series"] = df.groupby("sd_days")[["model", "sitar"]].count().min(axis=1)
    summ["failed"] = df.groupby("sd_days")[["model_failed", "sitar_failed"]].sum().sum(axis=1)
    summ["model_clipped_share"] = df.groupby("sd_days")["model_clipped"].sum() / (
        df.groupby("sd_days")["series"].count() * np.where(summ.index > 0, a.draws, 1))
    print(lab.round(3).to_string())
    print("mean over labs:\n", summ.round(3).to_string())
    (OUT / f"onset_precision_{a.tag}.json").write_text(json.dumps(
        {"mean_over_labs": {str(k): v for k, v in summ.round(4).to_dict(orient="index").items()},
         "by_lab": {f"{k}|{h}": v for (k, h), v in lab.round(4).to_dict(orient="index").items()},
         "draws": a.draws, "seed": SEED}, indent=1))


if __name__ == "__main__":
    main()
