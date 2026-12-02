"""Phase 5 sensitivity analyses and exploratory same-harvest transfer (added after critique round 1).

None of these analyses changes the predeclared Phase 4 comparison or selects a model. They test
how fragile its conclusions are:

1. Gaussian seed sensitivity. Phase 4 uses one fixed seed per barrel, so the Gaussian arms are one
   draw. Here the 5%/80% arm is refit for five further seed offsets (common.generate's documented
   seed_offset) to show the spread across draws.
2. Strictly causal replay. Phase 4 replay gives Ridge the gas reading taken ON the assay day, and the
   mechanism interpolates toward the NEXT reading. Here every replay input is lagged to readings taken
   strictly BEFORE the assay day (M0 with a held, strictly earlier forcing; M2/M4 refit on lagged features).
3. Exploratory same-harvest transfer. The frozen full-development models predict the qualified B rows
   (Figure 3 barrels T01/T04/T07 in air with an inlet censored at <0.05 uL/L and T09 at 5 C/10 uL/L,
   plus Gwanpua's own Figure 8B validation series at 0.06 uL/L). These rows were never used to fit
   M1-M4. M0's published parameters were calibrated on the Figure 3 'Cal' series, so M0 is in-sample
   for T01/T04/T07/T09 and out-of-calibration only for Figure 8B. All of these outcomes were viewed
   before, so this is NOT confirmation.
"""

from __future__ import annotations

from functools import partial
from unittest.mock import patch

from . import model_adapters as legacy  # must precede joblib (.deps path)
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from .common import PATHS, read_json, read_rows, write_rows

TARGET = legacy.TARGET
S0 = dict(name="S0", method="Real only", share=0.0)


def _equal_group_mae(rows, values, key="barrel"):
    groups = sorted({r[key] for r in rows})
    per = {g: float(np.mean([abs(v - r[TARGET]) for r, v in zip(rows, values) if r[key] == g])) for g in groups}
    return float(np.mean(list(per.values()))), per


# ------------------------------------------------------------------ 1. Gaussian seed sensitivity

def gaussian_seed_sensitivity(primary, offsets=(0, 1000, 2000, 3000, 4000, 5000)):
    # The Phase 4 seed is 2026 + barrel number, so small offsets would reuse another barrel's draw.
    # A stride of 1000 keeps every (barrel, offset) seed distinct.
    import methods  # Phase 4 module (already imported by the adapter)
    arm = next(a for a in legacy.options("protocol") if a["name"] == "S2_5_share_0.8")
    barrels = legacy.group_names(primary)
    rows, original = [], methods.shared_generate
    for task in ("protocol", "replay"):
        for model in ("M2", "M4"):
            base = []
            for held in barrels:
                real, test = legacy.split(primary, [held])
                fitted, *_ = legacy.fit(real, task, model, S0)
                base.append((test, fitted.predict(legacy.blind(test))))
            real_only = float(np.mean([np.mean(abs(v - [r[TARGET] for r in t])) for t, v in base]))
            for offset in offsets:
                with patch.object(methods, "shared_generate", partial(original, seed_offset=offset)):
                    maes = []
                    for held in barrels:
                        real, test = legacy.split(primary, [held])
                        fitted, *_ = legacy.fit(real, task, model, arm)
                        maes.append(float(np.mean(abs(fitted.predict(legacy.blind(test)) - [r[TARGET] for r in test]))))
                rows.append(dict(task=task, model=model, arm="S2_5_share_0.8", seed_offset=offset,
                                 equal_barrel_mae=float(np.mean(maes)), real_only_mae=real_only,
                                 change_vs_real_only=float(np.mean(maes)) - real_only,
                                 note="offset 0 = the fixed Phase 4 draw"))
    summary = []
    for task in ("protocol", "replay"):
        for model in ("M2", "M4"):
            own = [r["change_vs_real_only"] for r in rows if r["task"] == task and r["model"] == model]
            summary.append(dict(task=task, model=model, draws=len(own), min_change=min(own), max_change=max(own),
                                mean_change=float(np.mean(own)), sd_change=float(np.std(own, ddof=1)),
                                draws_better_than_real_only=sum(c < 0 for c in own)))
    return rows, summary


# ------------------------------------------------------------------ 2. Strictly causal replay

def _lagged(row, histories):
    """Replace every replay input by readings strictly before the assay day (held constant to the assay)."""
    days, gas = histories[row["barrel_id"], row["gas_scenario"]]
    day = float(row["storage_day"])
    known = days < day
    if not known.any():
        raise ValueError("No reading strictly before the assay day")
    kd, kg = days[known], gas[known]
    return dict(row, outlet_last_uL_L=float(kg[-1]), chamber_days=list(kd) + [day],
                chamber_ethylene_uL_L=list(kg) + [float(kg[-1])])


def causal_replay(primary):
    histories = legacy.verified_histories()
    lagged = [_lagged(r, histories) for r in primary]
    same_day = sum(float(r["gas_last_source_day"]) == float(r["storage_day"]) for r in primary)
    out = []
    m0_full = legacy.MechanisticModel("replay").predict(legacy.blind(primary))
    m0_lag = np.array([legacy.mechanism_prediction({k: v for k, v in r.items() if k != TARGET}, legacy.PUBLISHED,
                                                   "replay") for r in lagged])
    m0_protocol = legacy.MechanisticModel("protocol").predict(legacy.blind(primary))
    for label, values in (("M0 replay (Phase 4: full history)", m0_full), ("M0 replay strictly lagged", m0_lag),
                          ("M0 protocol (no gas)", m0_protocol)):
        mae, per = _equal_group_mae(primary, values)
        out.append(dict(model=label, equal_barrel_mae=mae, per_barrel=per))
    for model in ("M2", "M4"):
        for label, rows in (("Phase 4 same-day marker", primary), ("strictly lagged marker", lagged)):
            preds = np.empty(len(rows))
            for held in legacy.group_names(rows):
                real, _ = legacy.split(rows, [held])
                fitted, *_ = legacy.fit(real, "replay", model, S0)
                index = [i for i, r in enumerate(rows) if r["barrel"] == held]
                preds[index] = fitted.predict(legacy.blind([rows[i] for i in index]))
            mae, per = _equal_group_mae(rows, preds)
            out.append(dict(model=f"{model} replay S0 ({label}), barrel holdout", equal_barrel_mae=mae, per_barrel=per))
    return out, same_day


# ------------------------------------------------------------------ 3. Exploratory same-harvest transfer

def transfer_rows():
    extra = [dict(r, transfer_set="Fig3 qualified (B; M0 calibration series)") for r in legacy.load_data()[1]]
    audited = read_rows(PATHS["phase4_data"] / "audited_hass_source_records.csv")
    fig8 = []
    for r in audited:
        if r["figure"].startswith("8"):
            t = float(r["live_storage_temp_C"] or r["assay_temp_C"])
            fig8.append(dict(observation_id=r["id"], barrel=f"F8B-{t:g}C", storage_day=float(r["source_day"]),
                             temperature_C=t, assay_temperature_C=float(r["assay_temp_C"]),
                             inlet_numeric_uL_L=float(r["supplied_ethylene_uL_L"]), harvest=r["batch"],
                             time_origin=r["live_time_origin"], unit=r["original_unit"],
                             **{TARGET: float(r["original_value"])},
                             transfer_set="Fig8B validation series (B; different flow; M0 out-of-calibration)"))
    return extra + fig8


def exploratory_transfer(run_dir, freeze_dir):
    manifest = read_json(freeze_dir / "manifest.json")
    rows = transfer_rows()
    assert all(r["unit"] == "nmol/kg/s" for r in rows)
    trained = set(manifest["training_ids"])
    if trained & {r["observation_id"] for r in rows}:
        raise ValueError("Transfer rows overlap the development training rows")
    scored, summary = [], []
    with threadpool_limits(limits=1):
        for identifier in ("protocol_M0", "protocol_M1", "protocol_M2", "protocol_M4", "protocol_M2_S2", "protocol_M4_S2"):
            model = joblib.load(manifest["models"][identifier]["path"])
            values = model.predict(legacy.blind(rows))
            for r, v in zip(rows, values):
                scored.append(dict(model=identifier, transfer_set=r["transfer_set"], group=r["barrel"],
                                   observation_id=r["observation_id"], day=r["storage_day"], temperature_C=r["temperature_C"],
                                   inlet_uL_L=r["inlet_numeric_uL_L"], inlet_censored=bool(r.get("inlet_is_upper_bound")),
                                   observed=r[TARGET], prediction=float(v), unit="nmol/kg/s"))
            for group in sorted({r["barrel"] for r in rows}):
                own = [(r, v) for r, v in zip(rows, values) if r["barrel"] == group]
                summary.append(dict(model=identifier, group=group, transfer_set=own[0][0]["transfer_set"],
                                    temperature_C=own[0][0]["temperature_C"], inlet_uL_L=own[0][0]["inlet_numeric_uL_L"],
                                    points=len(own), mae=float(np.mean([abs(v - r[TARGET]) for r, v in own])),
                                    bias=float(np.mean([v - r[TARGET] for r, v in own]))))
    # Censored air inlets: bound M0 by the two ends of the stated interval [0, 0.05] uL/L.
    air = [r for r in rows if r.get("inlet_is_upper_bound")]
    m0 = legacy.MechanisticModel("protocol")
    bounds = {}
    for value in (0.0, 0.05):
        pred = m0.predict(legacy.blind([dict(r, inlet_numeric_uL_L=value) for r in air]))
        bounds[f"inlet_{value:g}"] = _equal_group_mae(air, pred)[0]
    learner_bounds = {}
    for identifier in ("protocol_M0", "protocol_M1", "protocol_M2", "protocol_M4"):
        model = joblib.load(manifest["models"][identifier]["path"])
        learner_bounds[identifier] = {f"inlet_{value:g}": _equal_group_mae(
            air, model.predict(legacy.blind([dict(r, inlet_numeric_uL_L=value) for r in air])))[0]
            for value in (0.0, 0.05)}
    write_rows(run_dir / "predictions" / "exploratory_transfer_predictions.csv", scored)
    write_rows(run_dir / "metrics" / "tables" / "12_exploratory_transfer.csv", summary)
    overall = {}
    for identifier in sorted({s["model"] for s in summary}):
        for label in ("Fig3", "Fig8B"):
            own = [s["mae"] for s in summary if s["model"] == identifier and s["transfer_set"].startswith(label)]
            overall[f"{identifier} | {label}"] = dict(equal_group_mae=float(np.mean(own)), groups=len(own))
    return dict(rows=len(rows), groups=len({r["barrel"] for r in rows}), equal_group_mae=overall,
                m0_air_inlet_censoring_bounds=bounds, air_inlet_censoring_bounds=learner_bounds,
                role="exploratory same-harvest altered-condition transfer",
                not_confirmation=("Same harvest; outcomes previously viewed; M0 was calibrated on the Figure 3 "
                                  "series. Air and 0.06 uL/L exposures lie outside the 1-10 uL/L range the "
                                  "learners were fitted on (extrapolation)."), summary=summary)


# ------------------------------------------------------------------ stage entry

def run_sensitivity(run_dir, primary, profile):
    with threadpool_limits(limits=1):
        seeds, seed_summary = gaussian_seed_sensitivity(primary)
        causal, same_day = causal_replay(primary)
    legacy.clear_caches()
    write_rows(run_dir / "metrics" / "tables" / "13_gaussian_seed_sensitivity.csv", seeds)
    write_rows(run_dir / "metrics" / "tables" / "13b_gaussian_seed_summary.csv", seed_summary)
    write_rows(run_dir / "metrics" / "tables" / "14_causal_replay.csv",
               [{k: v for k, v in r.items() if k != "per_barrel"} | {f"mae_{b}": m for b, m in r["per_barrel"].items()}
                for r in causal])
    return dict(gaussian_seed_summary=seed_summary, causal_replay=causal,
                replay_rows_with_same_day_gas_reading=same_day, primary_rows=len(primary),
                note="Sensitivity only; does not change the predeclared comparison or select a model.")


# ------------------------------------------------------------------ 4. validation data: Gwanpua Fig. 8 reproduction

PAPER_FIG8_EFFLUX_MAPE = {"F8B-20C": 60.0, "F8B-10C": 19.0}  # % (Gwanpua et al. 2018, Fig. 8B, PDF p. 9)
PAPER_FIG8_20C_PEAK = (0.86, 4.5)  # nmol/kg/s and day, read from the plotted model curve in Fig. 8B


def _fig8_gas():
    from .common import PROJECT
    gas = {}
    for r in read_rows(PROJECT / "data" / "reviewed" / "gwanpua2018_fig8a_chamber_gas_digitized.csv"):
        gas.setdefault(r["validation_group"], []).append((float(r["storage_day"]), float(r["chamber_ethylene_uL_L"])))
    return gas


def paper_validation_check(freeze_dir):
    """Replay the paper's own validation series (Fig. 8B) with its measured chamber gas (Fig. 8A, digitized):
    (a) does the unchanged mechanism reproduce the paper's simulated validation curve? (implementation check)
    (b) how do the frozen corrections compare when given the same measured-gas input? (exploratory transfer)"""
    manifest = read_json(freeze_dir / "manifest.json")
    gas = _fig8_gas()
    rows = [r for r in transfer_rows() if r["barrel"] in gas]
    out, scored = [], []
    for group, history in sorted(gas.items()):
        days, values = [d for d, _ in history], [v for _, v in history]
        own = []
        for r in rows:
            if r["barrel"] != group:
                continue
            index = max(i for i, d in enumerate(days) if d <= r["storage_day"])
            own.append(dict(r, chamber_days=days, chamber_ethylene_uL_L=values, chamber_unit="uL/L",
                            outlet_last_uL_L=values[index]))
        observed = np.array([r[TARGET] for r in own])
        for identifier in ("replay_M0", "replay_M1", "replay_M2", "replay_M4", "protocol_M0"):
            model = joblib.load(manifest["models"][identifier]["path"])
            predicted = model.predict(legacy.blind(own))
            mape = float(np.mean(abs(predicted - observed) / observed) * 100)
            out.append(dict(group=group, model=identifier, points=len(own), mae=float(np.mean(abs(predicted - observed))),
                            bias=float(np.mean(predicted - observed)), mape_y_normalised=mape,
                            paper_reported_mape=PAPER_FIG8_EFFLUX_MAPE.get(group) if identifier == "replay_M0" else None,
                            max_chamber_gas_uL_L=max(values),
                            note=("nominal 0.06 uL/L inlet: misrepresents the measured 13-45 uL/L chamber gas"
                                  if identifier.startswith("protocol") else
                                  "learner extrapolates: training gas range was about 0-12 uL/L"
                                  if identifier in ("replay_M2", "replay_M4") else "")))
            scored += [dict(group=group, model=identifier, day=r["storage_day"], observed=r[TARGET], prediction=float(v))
                       for r, v in zip(own, predicted)]
    # Dense simulated curve of the unchanged mechanism at 20 C for the peak comparison with the paper's figure.
    days, values = zip(*gas["F8B-20C"])
    kelvin = 20.0 + 273.15
    conversion = 1e-6 * 101325 / (8.314462618 * kelvin)
    grid = np.linspace(0.25, max(days), 120)
    _, curve = legacy.p4.simulate(list(grid), kelvin, lambda t: float(np.interp(t, days, values)) * conversion,
                                  tuple(legacy.PUBLISHED))
    peak = int(np.argmax(curve))
    return dict(rows=out, scored=scored, simulated_20C_peak=float(curve[peak]), simulated_20C_peak_day=float(grid[peak]),
                paper_20C_peak=PAPER_FIG8_20C_PEAK[0], paper_20C_peak_day=PAPER_FIG8_20C_PEAK[1],
                mape_note=("Our MAPE uses Eq. 12 as mean(|y - y_hat| / y). The paper's normalisation could not be "
                           "confirmed from the PDF text layer; its 60 %/19 % differ from ours, while the simulated "
                           "curve shape (peak height and day) matches the paper's plotted curve."),
                gas_source="data/reviewed/gwanpua2018_fig8a_chamber_gas_digitized.csv (digitized, approx. +/-1 uL/L)")
