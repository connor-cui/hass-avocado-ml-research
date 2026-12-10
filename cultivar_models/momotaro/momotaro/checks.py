"""Within-lab checks (frozen protocol section 9): leave-one-temperature-out inside A3 and the two experiment folds.
Reported only, no verdict; never external validation. AI-written (Claude), 2026-12-10.
"""
from __future__ import annotations

import copy

import numpy as np
from scipy.special import expit

from . import fit as FT
from . import model as M
from . import sitar as SI
from .data import add_weights
from .score import shape


def _reweight(series):
    return add_weights(copy.deepcopy(series))


def loto(series, spec, ea_primary, e1, workers=8):
    """Hold out one A3 temperature; refit on the remaining A3 series plus A1 (A1 left out of the 25 C fold); Ea
    refitted under E1, fixed at ea_primary under E2. Held-out predicted in cold start from mature green with the
    training A3 shared f0 and lab scale 1; SITAR fitted on the same series with the fold's Ea."""
    out = []
    a3 = [s for s in series if s["experiment"] == "A3"]
    for held in a3:
        train = [s for s in series if s["id"] != held["id"]
                 and not (held["temp_c"] == 25.0 and s["experiment"] == "A1")]
        train = _reweight(train)
        sp = FT.Spec(**{**spec.__dict__, "ea_fixed": None if e1 else ea_primary})
        r = FT.fit(train, sp, workers=workers)
        p = r["params"]
        f0 = float(expit(p["f0:A3"]))
        ym = M.efflux(held["t"], np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"], f0,
                      held["temp_c"], kdiff25=sp.kdiff25)
        sf = SI.fit_sitar(train, p["ea"])
        ys = SI.predict_cold(sf, held["t"], held["temp_c"], 0.0)
        out.append({"held_out": held["id"], "ea_fold": p["ea"], "fit_success": r["success"],
                    "sitar_success": sf["success"], "shape_model": shape(held["y"], ym),
                    "shape_sitar": shape(held["y"], ys)})
    return out


def experiment_folds(series, spec, ea_primary, e1, workers=8):
    """(i) fit A3 alone (Ea refitted under E1, fixed under E2), predict A1 traces from A3's shared f0 at 25 C;
    (ii) fit A1 alone with Ea at its primary value, predict A3 25 C from the weighted mean logit f0 of the A1 traces."""
    out = []
    a3 = _reweight([s for s in series if s["experiment"] == "A3"])
    a1 = _reweight([s for s in series if s["experiment"] == "A1"])
    r = FT.fit(a3, FT.Spec(**{**spec.__dict__, "ea_fixed": None if e1 else ea_primary}), workers=workers)
    p = r["params"]
    sf = SI.fit_sitar(a3, p["ea"])
    for s in a1:
        ym = M.efflux(s["t"], np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"],
                      float(expit(p["f0:A3"])), s["temp_c"], kdiff25=spec.kdiff25)
        out.append({"fold": "i_A3_to_A1", "series": s["id"], "shape_model": shape(s["y"], ym),
                    "shape_sitar": shape(s["y"], SI.predict_cold(sf, s["t"], s["temp_c"], 0.0))})
    r = FT.fit(a1, FT.Spec(**{**spec.__dict__, "ea_fixed": ea_primary}), workers=workers)
    p = r["params"]
    keys = [k for k in p if k.startswith("f0:A1")]
    w = np.array([r["weights"][s["id"]] for s in a1])
    lf = float(np.sum(w * np.array([p[f"f0:{s['f0_group']}"] for s in a1])) / w.sum())
    sf = SI.fit_sitar(a1, ea_primary)
    for s in [x for x in series if x["experiment"] == "A3" and x["temp_c"] == 25.0]:
        ym = M.efflux(s["t"], np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"], float(expit(lf)),
                      s["temp_c"], kdiff25=spec.kdiff25)
        out.append({"fold": "ii_A1_to_A3_25C", "series": s["id"], "shape_model": shape(s["y"], ym),
                    "shape_sitar": shape(s["y"], SI.predict_cold(sf, s["t"], s["temp_c"], 0.0)), "n_f0": len(keys)})
    return out
