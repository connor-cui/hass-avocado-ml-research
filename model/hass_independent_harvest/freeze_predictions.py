"""Freeze the published Gwanpua (2018) predictions for an independent Hass harvest.

Target data (not downloaded when this ran): Xavier, Rodrigues & Silva (2024), Foods 13:1150,
doi 10.17632/3xd9n945v8.1 — 478 Hass fruit from one 2022 Portuguese harvest, photographed daily
at 10 °C (T10), 20 °C (T20) and room temperature (Tamb, 15.8–21.7 °C, mean 18.7 °C), with a
5-stage ripening index. That harvest shares nothing with the 2017 New Zealand calibration batch.

The model is the verified eight-state implementation `model/Hass Avocado ML/step_2/mechanism.py`
with the published Table 2 parameters, unchanged. Scale-free predictions are frozen here because
photograph hue is not spectrophotometer hue: ratios of half-times between temperatures do not
depend on the colour scale. Parameter uncertainty: Monte Carlo over the Table 2 SDs of the three
activation energies and the four estimated rates (independent normals truncated at 5% of the
mean; Table 2 gives marginal SDs only, so correlations are ignored — stated limitation).

Run:  python freeze_predictions.py   ->  frozen_predictions.json (+ SHA-256 in the file name log)
"""
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "Hass Avocado ML" / "step_2"))
import mechanism as M  # noqa: E402

R, P = 8.314, 101325.0
DAYS = np.linspace(0.02, 80, 4000)
TEMPS = {"T10": 10.0, "T20": 20.0, "Tamb_mean": 18.7}
CHAMBER_UL_L = (0.0, 0.1)          # ventilated room vs mild accumulation (assumption, both frozen)
TABLE2 = dict(Vmax=(0.49, 0.08), kdiff=(1.36, 0.33), kclim=(0.35, 0.05), kEsoft=(0.09, 0.03),
              kEHue=(0.10, 0.01), Eadiff=(19000, 10000), Eaclim=(59000, 7800),
              EaEsoft=(136000, 11000), EaEHue=(275000, 16900))
HUE0, HUEFIX, F0, FFIX = 109.4, 29.5, 64.3, 5.0


def half_time(x, start, floor):
    level = (start + floor) / 2
    below = np.flatnonzero(x <= level)
    return float(DAYS[below[0]]) if below.size else math.nan


def run(params, energies, T_C, chamber_ppm):
    original = M.rates_at
    M.rates_at = lambda temperature, p: tuple(
        rate * math.exp(Ea * (1 / M.REFERENCE_K - 1 / temperature) / M.GAS_CONSTANT)
        for rate, Ea in zip(p[1:], energies))
    try:
        gas = chamber_ppm * 1e-6 * P / (R * (T_C + 273.15))
        states, _ = M.simulate(DAYS, T_C + 273.15, lambda t: gas, params)
    finally:
        M.rates_at = original
    return dict(hue_half_day=half_time(states[7], HUE0, HUEFIX),
                firmness_half_day=half_time(states[4], F0, FFIX),
                firmness_below_15N_day=float(DAYS[np.argmax(states[4] <= 15)]) if states[4][-1] <= 15 else math.nan)


def main(n_draws=400, seed=20261129):
    central_p = (0.49, 1.36, 0.35, 0.09, 0.10)
    central_E = (19000, 59000, 136000, 275000)
    out = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), model="model/Hass Avocado ML/step_2/mechanism.py",
               model_sha256=hashlib.sha256((HERE.parents[0] / "Hass Avocado ML" / "step_2" / "mechanism.py").read_bytes()).hexdigest(),
               target_dataset="doi:10.17632/3xd9n945v8.1 (not downloaded when frozen)", central={}, monte_carlo={})
    for c in CHAMBER_UL_L:
        res = {g: run(central_p, central_E, T, c) for g, T in TEMPS.items()}
        res["ratio_T10_over_T20"] = {k: res["T10"][k] / res["T20"][k] for k in res["T10"]}
        res["ratio_Tamb_over_T20"] = {k: res["Tamb_mean"][k] / res["T20"][k] for k in res["T10"]}
        out["central"][f"chamber_{c}_uL_L"] = res
    rng = np.random.default_rng(seed)
    draw = lambda k: max(rng.normal(*TABLE2[k]), 0.05 * TABLE2[k][0])
    for c in CHAMBER_UL_L:
        ratios = {"hue_half_day": [], "firmness_half_day": [], "firmness_below_15N_day": []}
        amb = {"hue_half_day": [], "firmness_half_day": [], "firmness_below_15N_day": []}
        for _ in range(n_draws):
            p = (draw("Vmax"), draw("kdiff"), draw("kclim"), draw("kEsoft"), draw("kEHue"))
            E = (draw("Eadiff"), draw("Eaclim"), draw("EaEsoft"), draw("EaEHue"))
            try:
                a, b, m = run(p, E, 10.0, c), run(p, E, 20.0, c), run(p, E, 18.7, c)
            except RuntimeError:
                continue
            for k in ratios:
                ratios[k].append(a[k] / b[k])
                amb[k].append(m[k] / b[k])
        q = lambda v: dict(n=int(np.isfinite(v).sum()), median=float(np.nanmedian(v)),
                           q05=float(np.nanquantile(v, 0.05)), q95=float(np.nanquantile(v, 0.95)))
        out["monte_carlo"][f"chamber_{c}_uL_L"] = dict(
            ratio_T10_over_T20={k: q(np.array(v)) for k, v in ratios.items()},
            ratio_Tamb_over_T20={k: q(np.array(v)) for k, v in amb.items()})
    out["preregistered_tests"] = [
        "H1 (temperature transfer): the 10 °C / 20 °C ratio of per-fruit colour-change half-times, estimated from "
        "segmented-photo hue trajectories with a hierarchical model, lies inside the frozen 90% Monte Carlo interval for "
        "hue_half_day (both chamber assumptions reported). Falsified if the estimate's 90% credible interval lies entirely outside it.",
        "H2 (same, firmness-proxy): the 10/20 ratio of days to ripening-index stage 3 (labels) lies inside the frozen interval "
        "for firmness_below_15N_day. Secondary, because the index mixes colour and touch.",
        "H3 (ordering): Tamb fruit (mean 18.7 °C) take longer than T20 fruit (ratio > 1).",
        "Already-known evidence, recorded before download: the dataset paper reports days-per-stage slopes 4.390 (T10), 2.116 (T20), "
        "1.929 (Tamb), i.e. ratio 2.07 and Tamb faster than T20; this was seen before freezing and is not counted as a test result.",
    ]
    text = json.dumps(out, indent=2)
    path = HERE / "frozen_predictions.json"
    path.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode()).hexdigest()
    (HERE / "frozen_predictions.sha256").write_text(f"{digest}  frozen_predictions.json\n", encoding="utf-8")
    print(text)
    print("sha256", digest)


if __name__ == "__main__":
    main()
