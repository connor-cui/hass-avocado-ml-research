"""Onset-spread predictive distributions for the development cold-start task (exploratory; design in the deviations
log, 2026-12-13). Model, SITAR and the flat curve get predictive samples built the same way: onset spread from the
training stage group, the grid rule for unstated temperatures, and log-scale observation noise. Draws and data are
centred over the observed times (the shape-score scale), then scored by central-interval coverage and sample CRPS.

    python -I scripts/micro_tom/onset_intervals_mt.py --tag lolo_primary_mt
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
from model.micro_tom import diagnostics_mt as D  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"
SEED = 20261211


def wmean_sd(v, w):
    v, w = np.asarray(v, float), np.asarray(w, float)
    m = float(np.sum(w * v))
    return m, float(np.sqrt(np.sum(w * (v - m) ** 2)))


def centre(m):
    return m - m.mean(axis=-1, keepdims=True)


def crps_sample(samples, obs):
    """Mean over points of the sample CRPS: E|X - y| - 0.5 E|X - X'| (samples: draws x points)."""
    a = np.mean(np.abs(samples - obs[None, :]), axis=0)
    s = np.sort(samples, axis=0)
    n = s.shape[0]
    i = np.arange(1, n + 1)[:, None]
    b = np.sum((2 * i - n - 1) * s, axis=0) / (n * n)
    return float(np.mean(a - b))


def scores(samples, zo):
    lo50, hi50 = np.percentile(samples, [25, 75], axis=0)
    lo90, hi90 = np.percentile(samples, [5, 95], axis=0)
    return {"cov50": float(np.mean((zo >= lo50) & (zo <= hi50))), "cov90": float(np.mean((zo >= lo90) & (zo <= hi90))),
            "crps": crps_sample(samples, zo), "width90": float(np.mean(hi90 - lo90))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    ap.add_argument("--draws", type=int, default=400)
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
        zt = [E.zc(s["y"], s["c"]) for s in train]
        sd_flat = float(np.sqrt(np.mean(np.concatenate([(z - z.mean()) ** 2 for z in zt]))))
        for sid in fold["test"]:
            ser = by_id[sid]
            zo = np.log(ser["y"] + ser["c"])
            zo = zo - zo.mean()
            n = len(zo)
            _, grp, w = E.stage_group(train, ser["stage"])
            g_mu, g_sd = wmean_sd([fold["gaps"][train[i]["id"]] for i in grp], w)
            b_mu, b_sd = wmean_sd([sit["b"][trax[i]["id"]] for i in grp], w)
            if ser["temp_stated"]:
                temps = np.full(a.draws, ser["temp"])
            else:
                temps = rng.choice(E.GRID, size=a.draws, p=E.GRID_W)
            gaps = rng.normal(g_mu, g_sd, a.draws)
            shifts = rng.normal(b_mu, b_sd, a.draws)
            dig = np.asarray(ser["sd_dig"], float)
            mech, mech_fixed, sitr = [], [], []
            for j in range(a.draws):
                T = float(temps[j])
                for gap, store in ((gaps[j], mech), (g_mu, mech_fixed)):
                    try:
                        pr = E.mech_cold(prob, shared, gap, ser, T)
                        if np.all(np.isfinite(pr)):
                            store.append(np.log(np.clip(pr, 0, None) + ser["c"]))
                    except (RuntimeError, ValueError):
                        pass
                t25 = E.BS.t25_arrhenius(ser["t"], T)
                sitr.append(sit["h"](t25 - shifts[j]))
            noise = lambda k, sd: rng.normal(0.0, 1.0, (k, n)) * np.sqrt(sd ** 2 + dig ** 2)[None, :]
            sets = {
                "model_onset": np.array(mech) + noise(len(mech), prob.sigma),
                "model_fixed_gap": np.array(mech_fixed) + noise(len(mech_fixed), prob.sigma),
                "sitar_onset": np.array(sitr) + noise(len(sitr), max(float(sit["s"]), 0.05)),
                "flat": np.zeros((a.draws, n)) + noise(a.draws, sd_flat),
            }
            for name, smp in sets.items():
                r = {"held": fold["held"], "series": sid, "method": name, "n_draws": len(smp),
                     "gap_sd": g_sd, "shift_sd": b_sd}
                r.update(scores(centre(smp), zo))
                rows.append(r)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"onset_intervals_{a.tag}.csv", index=False)
    lab = df.groupby(["method", "held"])[["cov50", "cov90", "crps", "width90"]].mean()
    summ = lab.groupby("method").mean()
    pts = df.assign(w=df.groupby(["method"])["series"].transform("count"))
    print(df.round(3).to_string())
    print(lab.round(3).to_string())
    print("mean over labs:\n", summ.round(3).to_string())
    (OUT / f"onset_intervals_{a.tag}.json").write_text(json.dumps(
        {"by_lab": {f"{m}|{h}": v for (m, h), v in lab.round(4).to_dict(orient="index").items()},
         "mean_over_labs": summ.round(4).to_dict(orient="index"), "draws": a.draws, "seed": SEED}, indent=1))


if __name__ == "__main__":
    main()
