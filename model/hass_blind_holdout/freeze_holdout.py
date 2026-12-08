"""Freeze the published Gwanpua, Qian & East (2018) predictions for an UNTOUCHED Hass data set at its temperatures,
before the data are opened. Same model, parameters and Monte Carlo scheme as
model/hass_independent_harvest/freeze_predictions.py (which froze the Xavier 2024 predictions), generalised to any
list of constant ripening temperatures. Predictions are SCALE-FREE: ratios of milestone times between temperatures
(firmness half-time, days to firmness <= 15 N, hue half-time), relative to a reference temperature.
AI-written (Claude).
  python freeze_holdout.py <tag> <ref_T> <T1> <T2> ...   ->  frozen_<tag>.json (+ .sha256)
"""
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[0]
sys.path.insert(0, str(ROOT / "hass_independent_harvest"))
import freeze_predictions as FP  # noqa: E402  (reuses run(), TABLE2, chamber assumptions; unchanged)


def main(tag, ref_T, temps, n_draws=400, seed=20261208):
    temps = sorted(set(float(t) for t in temps) | {float(ref_T)})
    central_p = (0.49, 1.36, 0.35, 0.09, 0.10)
    central_E = (19000, 59000, 136000, 275000)
    keys = ("hue_half_day", "firmness_half_day", "firmness_below_15N_day")
    out = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), tag=tag, reference_T_C=float(ref_T), temperatures_C=temps,
               model="model/Hass Avocado ML/step_2/mechanism.py via model/hass_independent_harvest/freeze_predictions.run",
               model_sha256=hashlib.sha256((ROOT / "Hass Avocado ML" / "step_2" / "mechanism.py").read_bytes()).hexdigest(),
               note="Frozen BEFORE the target data were opened. Ratios = milestone time at T / milestone time at the reference.",
               central={}, monte_carlo={})
    for c in FP.CHAMBER_UL_L:
        res = {f"T{t:g}": FP.run(central_p, central_E, t, c) for t in temps}
        res["ratio_to_ref"] = {f"T{t:g}": {k: res[f"T{t:g}"][k] / res[f"T{ref_T:g}"][k] for k in keys} for t in temps}
        out["central"][f"chamber_{c}_uL_L"] = res
    rng = np.random.default_rng(seed)
    draw = lambda k: max(rng.normal(*FP.TABLE2[k]), 0.05 * FP.TABLE2[k][0])
    for c in FP.CHAMBER_UL_L:
        ratios = {f"T{t:g}": {k: [] for k in keys} for t in temps}
        for _ in range(n_draws):
            p = (draw("Vmax"), draw("kdiff"), draw("kclim"), draw("kEsoft"), draw("kEHue"))
            E = (draw("Eadiff"), draw("Eaclim"), draw("EaEsoft"), draw("EaEHue"))
            try:
                runs = {t: FP.run(p, E, t, c) for t in temps}
            except RuntimeError:
                continue
            for t in temps:
                for k in keys:
                    ratios[f"T{t:g}"][k].append(runs[t][k] / runs[float(ref_T)][k])
        q = lambda v: dict(n=int(np.isfinite(v).sum()), median=float(np.nanmedian(v)),
                           q05=float(np.nanquantile(v, 0.05)), q95=float(np.nanquantile(v, 0.95)))
        out["monte_carlo"][f"chamber_{c}_uL_L"] = {T: {k: q(np.array(v, float)) for k, v in d.items()} for T, d in ratios.items()}
    text = json.dumps(out, indent=2)
    (HERE / f"frozen_{tag}.json").write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode()).hexdigest()
    (HERE / f"frozen_{tag}.sha256").write_text(f"{digest}  frozen_{tag}.json\n", encoding="utf-8")
    print(text)
    print("sha256", digest)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3:])
