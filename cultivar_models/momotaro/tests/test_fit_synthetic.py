"""Synthetic check: the fitter recovers known parameters on a design like the development data. AI-written."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import momotaro  # noqa: F401
import numpy as np
from scipy.special import logit
from momotaro import model as M, fit as FT, data as D


def make(truth, rng, noise=0.15):
    series = []
    for i in range(1, 6):
        t = np.arange(0, 21, 1.0)
        series.append({"id": f"A1-F2-T{i}", "experiment": "A1", "temp_c": 25.0, "f0_group": f"A1-T{i}",
                       "t": t, "quality": "B"})
    for T, n in ((15.0, 19), (20.0, 15), (25.0, 15)):
        series.append({"id": f"A3-F2-{int(T)}C", "experiment": "A3", "temp_c": T, "f0_group": "A3",
                       "t": np.arange(0, n, 1.0), "quality": "B"})
    p = {"log_theta": np.log(truth["theta"]), "log_kclim": np.log(truth["kclim"]), "ea": truth["ea"],
         "ls:DEV": 0.0, "log_sigma": np.log(noise)}
    for s in series:
        p[f"f0:{s['f0_group']}"] = logit(truth["f0"].get(s["f0_group"], 0.2))
    for s in series:
        y = FT.predict_series(p, s, FT.Spec())
        z = np.log(y + 0.1) + rng.normal(0, noise, y.size)
        s["y"] = np.clip(np.exp(z) - 0.1, 0, None)
        s["z"] = np.log(s["y"] + 0.1)
        s["sd_dig"] = np.full(y.size, 0.02)
    return D.add_weights(series), p


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    truth = {"theta": M.AC["theta25"], "kclim": M.AC["kclim25"], "ea": 70.0,
             "f0": {"A3": 0.2, "A1-T1": 0.18, "A1-T2": 0.22, "A1-T3": 0.2, "A1-T4": 0.25, "A1-T5": 0.16}}
    series, p = make(truth, rng)
    t0 = time.time()
    r = FT.fit(series, FT.Spec(), n_starts=2)
    print("fit s", round(time.time() - t0, 1), "obj", round(r["objective"], 3), "success", r["success"])
    q = r["params"]
    print("theta ratio", round(np.exp(q["log_theta"]) / truth["theta"], 3), "kclim ratio",
          round(np.exp(q["log_kclim"]) / truth["kclim"], 3), "Ea", round(q["ea"], 1), "sigma", round(np.exp(q["log_sigma"]), 3))
    t0 = time.time()
    sd, ok = FT.laplace_sd(r, series, FT.Spec())
    print("laplace SD Ea", round(sd, 2), ok, "s", round(time.time() - t0, 1))
