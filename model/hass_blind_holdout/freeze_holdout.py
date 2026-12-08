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


# --------------------------------------------------------------------------------------------- two-phase (cold hold, then ripening)
def run_two_phase(params, energies, T_pre, d_pre, T_rip, chamber_ppm):
    """d_pre days at T_pre (deg C), then ripening at T_rip from the end state; milestone days are counted FROM TRANSFER,
    with the same absolute firmness/hue levels as freeze_predictions.run. Same Arrhenius patch as FP.run."""
    from scipy.integrate import solve_ivp
    M = FP.M
    days = FP.DAYS

    def rates(TC):
        T = TC + 273.15
        return tuple(r * math.exp(Ea * (1 / M.REFERENCE_K - 1 / T) / M.GAS_CONSTANT) for r, Ea in zip(params[1:], energies))

    def gas(TC):
        return chamber_ppm * 1e-6 * FP.P / (FP.R * (TC + 273.15))
    r1 = rates(T_pre)
    y = list(M.initial_state(r1[0]))
    if d_pre > 0:
        g1 = gas(T_pre)
        s1 = solve_ivp(lambda t, s: M.rhs(s, g1, params[0], r1), (0, d_pre), y, method="LSODA", rtol=M.RTOL, atol=M.STATE_ATOL,
                       max_step=0.5)
        if not s1.success:
            raise RuntimeError(s1.message)
        y = s1.y[:, -1]
    r2, g2 = rates(T_rip), gas(T_rip)
    s2 = solve_ivp(lambda t, s: M.rhs(s, g2, params[0], r2), (0, days[-1]), y, method="LSODA", t_eval=days, rtol=M.RTOL,
                   atol=M.STATE_ATOL, max_step=0.5)
    if not s2.success:
        raise RuntimeError(s2.message)
    st = s2.y
    return dict(hue_half_day=FP.half_time(st[7], FP.HUE0, FP.HUEFIX),
                firmness_half_day=FP.half_time(st[4], FP.F0, FP.FFIX),
                firmness_below_15N_day=float(days[np.argmax(st[4] <= 15)]) if st[4][-1] <= 15 else math.nan)


def main_two_phase(tag, T_pre, d_pre, ref_T, temps, n_draws=400, seed=20261208):
    temps = sorted(set(float(t) for t in temps) | {float(ref_T)})
    keys = ("hue_half_day", "firmness_half_day", "firmness_below_15N_day")
    central_p, central_E = (0.49, 1.36, 0.35, 0.09, 0.10), (19000, 59000, 136000, 275000)
    out = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), tag=tag, hold=dict(T_C=T_pre, days=d_pre),
               reference_T_C=float(ref_T), temperatures_C=temps, note="Frozen BEFORE the target data were opened. Days counted from transfer.",
               model_sha256=hashlib.sha256((ROOT / "Hass Avocado ML" / "step_2" / "mechanism.py").read_bytes()).hexdigest(),
               central={}, monte_carlo={})
    for c in FP.CHAMBER_UL_L:
        res = {f"T{t:g}": run_two_phase(central_p, central_E, T_pre, d_pre, t, c) for t in temps}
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
                runs = {t: run_two_phase(p, E, T_pre, d_pre, t, c) for t in temps}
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
    print("sha256", digest)


# --------------------------------------------------------------------------------------------- tolerant solve (disclosed numerical handling)
GAS_TOL = 2e-11          # = mechanism.STATE_ATOL[0]: negative gas within the solver's own absolute tolerance is numerical zero


def _solve(params, energies, T_C, chamber_ppm, y0, t_end, t_eval):
    from scipy.integrate import solve_ivp
    M = FP.M
    TK = T_C + 273.15
    r = tuple(k * math.exp(Ea * (1 / M.REFERENCE_K - 1 / TK) / M.GAS_CONSTANT) for k, Ea in zip(params[1:], energies))
    g = chamber_ppm * 1e-6 * FP.P / (FP.R * TK)
    s = solve_ivp(lambda t, y: M.rhs(y, g, params[0], r), (0, t_end), y0, method="LSODA", t_eval=t_eval,
                  rtol=M.RTOL, atol=M.STATE_ATOL, max_step=0.5)
    if not s.success:
        raise RuntimeError(s.message)
    st = s.y
    # the module's validity checks, except that gas >= -GAS_TOL (instead of >= 0) is accepted
    if (not np.isfinite(st).all() or st[0].min() < -GAS_TOL or st[1].min() < 0 or st[1].max() > 1
            or st[[2, 3, 5, 6]].min() < -1e-6 or st[4].min() < M.FIRMNESS_FLOOR - 1e-6 or st[7].min() < M.HUE_FLOOR - 1e-6):
        raise RuntimeError("invalid states")
    return st, r


def milestones(st):
    days = FP.DAYS
    return dict(hue_half_day=FP.half_time(st[7], FP.HUE0, FP.HUEFIX),
                firmness_half_day=FP.half_time(st[4], FP.F0, FP.FFIX),
                firmness_below_15N_day=float(days[np.argmax(st[4] <= 15)]) if st[4][-1] <= 15 else math.nan)


def run_tol(params, energies, T_pre, d_pre, T_rip, chamber_ppm):
    """One-phase (d_pre = 0, T_pre = T_rip) or two-phase run with the tolerant check. Days counted from transfer."""
    M = FP.M
    TKp = T_pre + 273.15
    k_diff_pre = params[1] * math.exp(energies[0] * (1 / M.REFERENCE_K - 1 / TKp) / M.GAS_CONSTANT)
    y = list(M.initial_state(k_diff_pre))
    if d_pre > 0:
        st1, _ = _solve(params, energies, T_pre, chamber_ppm, y, d_pre, None)
        y = st1[:, -1]
    st, _ = _solve(params, energies, T_rip, chamber_ppm, y, FP.DAYS[-1], FP.DAYS)
    return milestones(st)


def freeze(tag, ref_T, temps, T_pre=None, d_pre=0.0, n_draws=400, seed=20261208):
    """Frozen central + Monte Carlo ratios to ref_T for each temperature; constant (T_pre None) or after a cold hold."""
    temps = sorted(set(float(t) for t in temps) | {float(ref_T)})
    keys = ("hue_half_day", "firmness_half_day", "firmness_below_15N_day")
    cp, cE = (0.49, 1.36, 0.35, 0.09, 0.10), (19000, 59000, 136000, 275000)
    pre = (lambda t: t) if T_pre is None else (lambda t: T_pre)
    out = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), tag=tag, reference_T_C=float(ref_T), temperatures_C=temps,
               hold=None if T_pre is None else dict(T_C=T_pre, days=d_pre),
               model_sha256=hashlib.sha256((ROOT / "Hass Avocado ML" / "step_2" / "mechanism.py").read_bytes()).hexdigest(),
               note="Frozen BEFORE the target data were opened. Ratio = milestone days at T / at reference (from transfer).",
               numerical=f"tolerant validity check: gas >= -{GAS_TOL} accepted (solver tolerance); otherwise mechanism.simulate's checks",
               central={}, monte_carlo={})
    for c in FP.CHAMBER_UL_L:
        res = {f"T{t:g}": run_tol(cp, cE, pre(t), d_pre, t, c) for t in temps}
        res["ratio_to_ref"] = {f"T{t:g}": {k: res[f"T{t:g}"][k] / res[f"T{ref_T:g}"][k] for k in keys} for t in temps}
        out["central"][f"chamber_{c}_uL_L"] = res
    rng = np.random.default_rng(seed)
    draw = lambda k: max(rng.normal(*FP.TABLE2[k]), 0.05 * FP.TABLE2[k][0])
    for c in FP.CHAMBER_UL_L:
        ratios = {f"T{t:g}": {k: [] for k in keys} for t in temps}
        n_fail = 0
        for _ in range(n_draws):
            p = (draw("Vmax"), draw("kdiff"), draw("kclim"), draw("kEsoft"), draw("kEHue"))
            E = (draw("Eadiff"), draw("Eaclim"), draw("EaEsoft"), draw("EaEHue"))
            try:
                runs = {t: run_tol(p, E, pre(t), d_pre, t, c) for t in temps}
            except RuntimeError:
                n_fail += 1
                continue
            for t in temps:
                for k in keys:
                    ratios[f"T{t:g}"][k].append(runs[t][k] / runs[float(ref_T)][k])
        q = lambda v: dict(n=int(np.isfinite(v).sum()), median=float(np.nanmedian(v)),
                           q05=float(np.nanquantile(v, 0.05)), q95=float(np.nanquantile(v, 0.95)))
        out["monte_carlo"][f"chamber_{c}_uL_L"] = {T: {k: q(np.array(v, float)) for k, v in d.items()} for T, d in ratios.items()}
        out["monte_carlo"][f"chamber_{c}_uL_L"]["n_failed_draws"] = n_fail
    text = json.dumps(out, indent=2)
    (HERE / f"frozen_{tag}.json").write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode()).hexdigest()
    (HERE / f"frozen_{tag}.sha256").write_text(f"{digest}  frozen_{tag}.json\n", encoding="utf-8")
    print("frozen", tag, "sha256", digest, flush=True)
    return out
