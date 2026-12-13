"""Avocado parent for the Micro-Tom prior sensitivity (protocol v1.0 section 8, "Avocado sensitivity values").

AI-written (Claude), 2026-12-13. New file. Gwanpua, Qian & East (2018) Table 2 reference rates at T_REF = 283 K:
Vmax_C2H4 = 0.49, kdiff_ref = 1.36 d^-1, kclim_ref = 0.35 d^-1 (as transcribed and checked in
`model/Hass Avocado ML/step_2/mechanism.py`, PUBLISHED, and its verify_inputs.py Table 2 check), and
Km_clim = 0.016 mol m^-3 (`model/ethylene_model_core.py`). Ea_clim 59 kJ/mol and Ea_diff 19 kJ/mol as in
`simulate_ac`. The prior acts on log theta = log(kdiff(25 C) Km_clim / Vmax) and log kclim(25 C), computed by
`fit_mt.log_theta25_kclim25`, the same transform used for the Ailsa Craig parent.

Run as a script to print and record the values (results/micro_tom_fit/avocado_parent.json).
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

AVOCADO_TABLE2 = {"Vmax": 0.49, "kdiff_ref": 1.36, "kclim_ref": 0.35, "Km_clim": 0.016, "Ea_clim": 59000.0}


def avocado_shared():
    return dict(AVOCADO_TABLE2)


if __name__ == "__main__":
    import numpy as np
    from model.ailsa_craig.simulate_ac import arrhenius, EA_DIFF, take_off_threshold
    from model.micro_tom.fit_mt import log_theta25_kclim25, parent_shared
    out = {}
    for name in ["avocado", "ailsa_craig"]:
        s = parent_shared(name)
        lt, lk = log_theta25_kclim25(s)
        fs = {T: take_off_threshold(s["Vmax"], arrhenius(s["kdiff_ref"], EA_DIFF, T + 273.15),
                                    arrhenius(s["kclim_ref"], s["Ea_clim"], T + 273.15), s["Km_clim"])
              for T in (20.0, 22.0, 25.0)}
        out[name] = {"shared": s, "log_theta25": lt, "theta25": float(np.exp(lt)), "log_kclim25": lk,
                     "kclim25": float(np.exp(lk)), "f_star": fs}
    p = ROOT / "results" / "micro_tom_fit" / "avocado_parent.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
