"""Reusable API for bounded scenarios using protected model implementations.

The self-contained method notebook embeds its own equations so Run All needs
no project imports. This separate API preserves explicit conditions, lineage
and optional exports for existing callers and regression comparisons.

Gwanpua, Qian & East (2018), Modelling ethylene regulated changes in 'Hass'
avocado quality, doi:10.1016/j.postharvbio.2017.10.002: Eqs. 1–11.
Wendering & Nikoloski (2026), Machine learning for mechanistic modeling of plant
metabolic pathways, doi:10.1093/jxb/erag400: mechanistic parameter sampling.

This is an adaptation, not a reproduction of a named algorithm in that review.
Independent uniform/log-uniform bounds are designed scenarios, NOT confidence
intervals or learned biological distributions. No fitting or neural training
occurs here. See Synthetic_Data_Methods.md for conditions and limitations.
"""
# Resolve project paths when launched directly by VS Code or another editor.
# Package imports already resolve correctly when using `python -m ...`.
if __package__ in (None, ""):
    from pathlib import Path
    import sys
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(PROJECT_ROOT))

from copy import deepcopy
from dataclasses import dataclass
import ast
import hashlib
import json
import textwrap
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from model import ethylene_model_core as tomato
from synthetic_data.synthetic_data_io import (ROOT, COLUMNS, EMISSION, GenerationResult,
                               convert_emission, positive_integer, TIME_ORIGINS, runtime_provenance)

_PROVENANCE = json.loads((ROOT / "model/source_provenance.json").read_text(encoding="utf-8"))
REFERENCE_DEFINITION_HASH = _PROVENANCE["avocado_scientific_ast_sha256"]
TOMATO_HASH = _PROVENANCE["tomato_core_sha256"]
TOMATO_DEFINITION_HASH = _PROVENANCE["tomato_definition_sha256"]
PARAMETERS_8 = ("Vmax_C2H4", "kdiff_ref", "kclim_ref", "kEsoft_ref", "kEHue_ref")
STATES_8 = ("C2H4", "fclim", "Esoft", "Esoft_pre", "F", "EHue", "EHue_pre", "Hue")
STATES_5 = ("C2H4", "fclim", "EHue", "EHue_pre", "Hue")


def _verify_file(name, expected):
    content = (ROOT / name).read_bytes()
    if hashlib.sha256(content).hexdigest() != expected:
        raise RuntimeError(f"{name} changed: review model provenance and adapter parity before use.")
    return content


def _reference_definitions():
    """Select existing functions/constants only; never execute notebook fitting.

    A reviewed AST fingerprint pins scientific constants/functions. Ordinary
    notebook outputs or execution counters are not scientific model changes.
    AST selection is for isolation, not an untrusted-code sandbox.
    """
    document = json.loads((ROOT / "model/baseline/Model_Final.ipynb").read_bytes())
    source = "\n".join(textwrap.dedent("".join(cell["source"]))
                       for cell in document["cells"] if cell["cell_type"] == "code")
    tree = ast.parse(source)
    selected = []
    functions = {"arrhenius_rate", "ethylene_microliter_per_L_to_molm3",
                 "ethylene_efflux", "initial_C2H4_from_efflux", "fruit_model"}
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "t_eth" for t in node.targets):
            break  # Everything from the experimental-data section onward is excluded.
        if isinstance(node, ast.Assign):
            ast.literal_eval(node.value)  # Constants only, never arbitrary assignment expressions.
            selected.append(node)
        elif isinstance(node, ast.FunctionDef) and node.name in functions:
            selected.append(node)
    definitions = ast.Module(body=selected, type_ignores=[])
    fingerprint = hashlib.sha256(ast.dump(definitions, include_attributes=False).encode()).hexdigest()
    if fingerprint != REFERENCE_DEFINITION_HASH:
        raise RuntimeError("Avocado scientific definitions changed: review source fidelity and adapter parity.")
    namespace = {"np": np}
    exec(compile(definitions, "Model_Final.ipynb:definitions", "exec"), namespace)
    if not functions.issubset(namespace):
        raise RuntimeError("Reference scientific definitions are incomplete.")
    return namespace


def _finite_positive(value, name):
    if isinstance(value, (bool, np.bool_)) or not np.isscalar(value) or np.iscomplexobj(value) or not np.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a finite positive scalar.")
    return float(value)


@dataclass(frozen=True)
class SamplingConfig:
    # Use the caller's parameter ranges, storage conditions, and source for those choices.
    model: str
    lower: tuple
    upper: tuple
    distributions: tuple
    parameter_source: str
    storage_temperature_k: float
    external_ethylene_mol_m3: float
    gas_temperature_k: float
    gas_pressure_pa: float
    initial_state: tuple | None = None
    initial_state_source: str = ""
    trajectories: int = 100
    seed: int = 2026
    solver: str = "LSODA"
    rtol: float = 1e-8
    atol: float = 1e-10
    run_id: str = "ode"


class ModelAdapter:
    """Separate eight-state avocado reference and frozen five-state tomato fit.

    The eight-state reference retains avocado constants, density and endpoints.
    Supplying tomato initials does NOT make it a calibrated tomato model.
    The five-state model remains restricted to 25 C, air and days 0–9.
    """
    def __init__(self, config):
        self.config = config
        for name in ["storage_temperature_k", "gas_temperature_k", "gas_pressure_pa", "rtol", "atol"]:
            _finite_positive(getattr(config, name), name)
        external = config.external_ethylene_mol_m3
        if not np.isscalar(external) or np.iscomplexobj(external) or not np.isfinite(external) or external < 0:
            raise ValueError("External ethylene must be finite and nonnegative in mol/m³.")
        if config.solver not in {"LSODA", "RK45", "DOP853", "Radau", "BDF"}:
            raise ValueError("Unsupported solve_ivp method.")
        # Choose a model, then check that the inputs match the conditions it supports.
        if config.model == "tomato_five_state":
            _verify_file("model/ethylene_model_core.py", TOMATO_HASH)
            document = json.loads((ROOT / "model/baseline/Synthetic_Data_Tomato.ipynb").read_bytes())
            definitions = "\n".join("".join(cell["source"]) for cell in document["cells"]
                                    if cell["cell_type"] == "code"
                                    and "model-definition" in cell.get("metadata", {}).get("tags", []))
            if (hashlib.sha256(definitions.encode()).hexdigest() != TOMATO_DEFINITION_HASH
                    or TOMATO_DEFINITION_HASH != tomato.CANONICAL_DEFINITION_SHA256):
                raise RuntimeError("Tomato scientific definitions changed: refresh the reviewed helper and verify parity.")
            if config.storage_temperature_k != tomato.T or config.external_ethylene_mol_m3 != tomato.C2H4out:
                raise ValueError("The frozen tomato model supports only 298.15 K and external ethylene zero.")
            if config.initial_state is not None:
                raise ValueError("Tomato initial conditions come from the unchanged finalized model.")
            self.parameter_names, self.state_names = tuple(tomato.PARAMETER_NAMES), STATES_5
            self.source_hash = TOMATO_HASH
            self.reference = None
        elif config.model == "avocado_eight_state":
            self.reference = _reference_definitions()
            self.parameter_names, self.state_names = PARAMETERS_8, STATES_8
            self.source_hash = REFERENCE_DEFINITION_HASH
            if np.iscomplexobj(config.initial_state):
                raise ValueError("Initial states must be real; complex parts cannot be discarded.")
            y0 = np.asarray(config.initial_state, dtype=float)
            if y0.shape != (8,) or not np.isfinite(y0).all() or np.any(y0 < 0) or not 0 < y0[1] < 1:
                raise ValueError("Supply eight finite nonnegative initial states with 0 < fclim < 1.")
            if y0[4] < self.reference["Ffix"] or y0[7] < self.reference["Huefix"]:
                raise ValueError("Initial firmness/hue cannot be below the fixed avocado endpoints.")
            # Table 2 expresses both enzyme pools as percentages. Accepting
            # fractions with the unchanged percent-based quality coefficients
            # would silently reduce the quality-change rate by a factor of 100.
            if not np.allclose([y0[2] + y0[3], y0[5] + y0[6]], 100., atol=1e-8, rtol=0):
                raise ValueError("Avocado active+precursor enzyme pools must each total 100 percent; do not pass fractions.")
            if not config.initial_state_source.strip():
                raise ValueError("Document the source of the eight-state initial conditions.")
        else:
            raise ValueError("model must be tomato_five_state or avocado_eight_state.")

    def validate_times(self, times):
        if np.iscomplexobj(times):
            raise ValueError("Times must be real; complex parts cannot be discarded.")
        if np.asarray(times).dtype.kind in "bMm":
            raise ValueError("Simulation times must be numeric days, not booleans, dates or durations.")
        times = np.asarray(times, dtype=float)
        if times.ndim != 1 or not len(times) or not np.isfinite(times).all() or times[0] < 0 or np.any(np.diff(times) <= 0):
            raise ValueError("Times must be finite, nonnegative and strictly increasing from the stated initial time.")
        if self.config.model == "tomato_five_state" and times[-1] > 9:
            raise ValueError("Frozen tomato calibration is limited to days 0–9.")
        return times

    def initial_conditions(self, parameters):
        if self.reference is not None:
            return np.asarray(self.config.initial_state, dtype=float).copy()
        # Work back from the fixed starting emission to the gas inside the fruit.
        kd = tomato.effective_rates(parameters)[0]
        return np.array([tomato.initial_C2H4_from_efflux(tomato.phi_eff_0, kd), parameters[-1],
                         tomato.EHue_0, tomato.EHue_pre_0, tomato.Hue_0])

    def _check_shape(self, states, times):
        if np.iscomplexobj(states):
            raise RuntimeError("Solver returned complex states.")
        states = np.asarray(states, dtype=float)
        if states.shape != (len(self.state_names), len(times)) or not np.isfinite(states).all():
            raise RuntimeError("Solver returned invalid state shape or nonfinite states.")
        return states

    def simulate(self, parameters, times):
        config = self.config
        times = self.validate_times(times)
        if np.iscomplexobj(parameters):
            raise ValueError("Parameters must be real; complex parts cannot be discarded.")
        p = np.asarray(parameters, dtype=float)
        if p.shape != (5,) or not np.isfinite(p).all() or np.any(p <= 0):
            raise ValueError("Expected five finite positive parameters in documented order.")
        if self.reference is None and p[-1] >= 1:
            raise ValueError("Tomato fclim_0 must be strictly below one.")
        # Adjust the rates for storage temperature. Check them before starting the solver.
        with np.errstate(over="raise", divide="raise", invalid="raise", under="ignore"):
            if self.reference is None:
                rates = tomato.effective_rates(p)
            else:
                energies = [self.reference[key] for key in ["Eadiff", "Eaclim", "EaEsoft", "EaEHue"]]
                rates = self.reference["arrhenius_rate"](p[1:], np.asarray(energies), config.storage_temperature_k)
        if not np.isfinite(rates).all() or np.any(rates <= 0):
            raise ValueError("Effective rates are numerically zero/nonfinite; revise the parameter/temperature design.")
        y0 = self.initial_conditions(p)
        if not np.isfinite(y0).all():
            raise ValueError("Initial conditions are nonfinite for this parameter vector.")
        # Start at day zero and solve the model for the days the caller asked for.
        if self.reference is None:
            states, _ = tomato.simulate(p, times, rtol=config.rtol, atol=config.atol, method=config.solver)
            states = self._check_shape(states, times)
            nmol = tomato.ethylene_efflux(states[0], tomato.effective_rates(p)[0])
        else:
            ref = self.reference
            if times[-1] == 0:
                states = y0[:, None]
            else:
                result = solve_ivp(ref["fruit_model"], (0., times[-1]), y0, t_eval=times,
                                   args=(config.storage_temperature_k, config.external_ethylene_mol_m3, *p),
                                   method=config.solver, rtol=config.rtol, atol=config.atol)
                if not result.success or not np.array_equal(result.t, times):
                    raise RuntimeError(f"ODE solver failed or returned incomplete times: {result.message}")
                states = result.y
            states = self._check_shape(states, times)
            kd = rates[0]
            nmol = ref["ethylene_efflux"](states[0], kd)
        if np.min(states) < -1e-7 or np.max(states[1]) > 1 + 1e-7:
            raise RuntimeError("Solver returned states outside physical bounds.")
        # Enzyme shifts between the active and precursor pools. Check that each total stays fixed.
        pairs = [(2, 3), (5, 6)] if self.reference is not None else [(2, 3)]
        for active, precursor in pairs:
            if not np.allclose(states[active] + states[precursor], y0[active] + y0[precursor], atol=1e-5, rtol=0):
                raise RuntimeError("Enzyme conservation failed.")
        # Check that hue and, for avocado, firmness fall toward their fixed limits.
        endpoints = [(4, self.reference["Ffix"]), (7, self.reference["Huefix"])] if self.reference is not None else [(4, tomato.Huefix)]
        for state, endpoint in endpoints:
            if np.min(states[state]) < endpoint - 1e-7 or np.max(states[state]) > y0[state] + 1e-7 or np.any(np.diff(states[state]) > 1e-5):
                raise RuntimeError("Firmness/hue violate the unchanged model's bounds.")
        # Convert moles of gas to volume at the reporting temperature and pressure.
        emission = convert_emission(nmol, "nmol/kg/s", gas_temperature_k=config.gas_temperature_k,
                                    gas_pressure_pa=config.gas_pressure_pa)
        if emission.shape != times.shape or not np.isfinite(emission).all() or np.any(emission < 0):
            raise RuntimeError("Nonfinite, negative or incorrectly shaped predicted emissions.")
        return states, emission, y0


def reference_initial_conditions(parameters, *, storage_temperature_k):
    """Explicit convenience: paper/reference initial values, NOT tomato estimates.

    Returned initial concentration uses the supplied diffusion rate. Subsequent
    sampling holds this caller-supplied state fixed; the manifest records it.
    """
    ref = _reference_definitions()
    if np.iscomplexobj(parameters):
        raise ValueError("Reference parameters must be real.")
    p = np.asarray(parameters, dtype=float)
    if p.shape != (5,) or not np.isfinite(p).all() or np.any(p <= 0):
        raise ValueError("Expected five positive reference parameters.")
    temperature = _finite_positive(storage_temperature_k, "storage_temperature_k")
    kd = ref["arrhenius_rate"](p[1], ref["Eadiff"], temperature)
    return (ref["initial_C2H4_from_efflux"](ref["phi_eff_0"], kd), ref["fclim_0"],
            ref["Esoft_0"], ref["Esoft_pre_0"], ref["F_0"], ref["EHue_0"], ref["EHue_pre_0"], ref["Hue_0"])


def generate(times, config, rng=None, *, context):
    """Generate one set of parameter scenarios, retaining every successful curve.

    context supplies fruit/study/group/lineage, cultivar/genotype/treatment,
    time_origin, partition and reference. It describes a single condition group.
    All scenarios retain one partition and calibration lineage. Failures are
    logged with their sampled vector, never replaced until the target count fits.
    """
    adapter = ModelAdapter(config)
    times = adapter.validate_times(times)
    count = positive_integer(config.trajectories, "trajectories")
    required = {"Fruit", "study_id", "group_id", "leakage_group", "cultivar", "genotype",
                "treatment", "time_origin", "temperature_role", "partition", "Reference"}
    if not required.issubset(context) or any(not isinstance(context[k], str) or not context[k].strip() for k in required):
        raise ValueError(f"Supply nonempty string context fields: {sorted(required)}")
    if context["time_origin"] not in TIME_ORIGINS or context["partition"] not in {"train", "unassigned"}:
        raise ValueError("Use a documented time origin and train/unassigned partition; scenarios cannot supply independent validation.")
    if context["temperature_role"] != "fruit_storage":
        raise ValueError("ODE temperature must describe fruit storage, not greenhouse, gas measurement or preserved tissue.")
    if not config.parameter_source.strip() or not config.run_id.strip():
        raise ValueError("Document parameter bounds and provide a run_id.")
    if np.iscomplexobj(config.lower) or np.iscomplexobj(config.upper):
        raise ValueError("Parameter bounds must be real; complex parts cannot be discarded.")
    lower, upper = np.asarray(config.lower, float), np.asarray(config.upper, float)
    if lower.shape != (5,) or upper.shape != (5,) or not np.isfinite(lower).all() or not np.isfinite(upper).all() or np.any(lower <= 0) or np.any(upper < lower):
        raise ValueError("Five finite positive ordered parameter bounds are required.")
    if config.model == "tomato_five_state" and upper[-1] >= 1:
        raise ValueError("All fclim_0 scenarios must be strictly below one.")
    distributions = tuple(config.distributions)
    if len(distributions) != 5 or not set(distributions).issubset({"uniform", "loguniform"}):
        raise ValueError("Each parameter needs an explicit uniform or loguniform distribution.")
    if rng is not None and not isinstance(rng, np.random.Generator):
        raise TypeError("rng must be a NumPy Generator.")
    # Use the caller's generator or start one from the seed. Save its state before drawing.
    generator = np.random.default_rng(config.seed) if rng is None else rng
    rng_state = deepcopy(generator.bit_generator.state)
    # Draw all candidates once. Failed solves do not perturb subsequent samples.
    unit_draws = generator.random((count, 5))
    parameters = np.empty_like(unit_draws)
    for j, distribution in enumerate(distributions):
        # Spread the draws evenly across the range on the chosen scale.
        if distribution == "uniform":
            parameters[:, j] = lower[j] + unit_draws[:, j] * (upper[j] - lower[j])
        else:
            # Work in logs to spread draws by ratios, then return to the parameter's units.
            log_lower = np.log(lower[j])
            log_upper = np.log(upper[j])
            log_sample = log_lower + unit_draws[:, j] * (log_upper - log_lower)
            parameters[:, j] = np.exp(log_sample)
        parameters[:, j] = np.clip(parameters[:, j], lower[j], upper[j])  # Roundoff only.
    rows, records, trajectories = [], [], []
    for attempt, p in enumerate(parameters):
        # Give every attempt an ID so we can link its rates to a curve or a failure.
        trajectory_id = f"{config.run_id}:{attempt}"
        detail = dict(trajectory_id=trajectory_id, parameters=dict(zip(adapter.parameter_names, p.tolist())),
                      initial_state=None, validity="accepted", error=None)
        try:
            with np.errstate(over="raise", divide="raise", invalid="raise"):
                detail["initial_state"] = adapter.initial_conditions(p).tolist()
            states, emission, initial = adapter.simulate(p, times)
        except (RuntimeError, ValueError, FloatingPointError, OverflowError) as error:
            detail.update(validity="rejected", error=f"{type(error).__name__}: {error}")
            trajectories.append(detail)
            continue
        detail.update(initial_state=initial.tolist(), states=states.tolist(), times=times.tolist())
        trajectories.append(detail)
        # Write one row per time point and link it to the attempt that produced it.
        for j, time in enumerate(times):
            rows.append({"Fruit": context["Fruit"], "Time (days)": time, "Ethylene (ppm)": np.nan,
                         EMISSION: emission[j], "Temp (°C)": config.storage_temperature_k - 273.15,
                         "Std Dev": np.nan, "Reference": f"SYNTHETIC ODE scenario; basis: {context['Reference']}", "Image": pd.NA})
            records.append(dict(context, record_id=f"{trajectory_id}:{j}", trajectory_id=trajectory_id,
                                output_row=len(rows)-1, source_status="simulated", temperature_role="fruit_storage",
                                image_match_level="none", error_kind="none", validity="accepted",
                                generation_method="bounded_ode_parameter_sampling"))
    # Keep the settings and attempt log with the table so the run can be traced.
    settings = dict(method="bounded_ode_parameter_sampling", run_id=config.run_id,
                    model=config.model, source_sha256=adapter.source_hash, requested_times=times.tolist(),
                    source_fingerprint_kind="avocado scientific AST" if adapter.reference else "tomato helper file",
                    tomato_definition_sha256=TOMATO_DEFINITION_HASH if not adapter.reference else None,
                    parameter_names=adapter.parameter_names, state_names=adapter.state_names,
                    parameter_units=dict(zip(adapter.parameter_names,
                        ("mol/m³", "1/day", "1/day", "1/day", "fraction") if not adapter.reference
                        else ("mol/m³", "1/day", "1/day", "1/day", "1/day"))),
                    state_units=dict(zip(adapter.state_names,
                        ("mol/m³ of fruit", "fraction", "percent capacity", "percent capacity", "HSV degrees")
                        if not adapter.reference else
                        ("mol/m³ of fruit", "fraction", "percent capacity", "percent capacity", "N",
                         "percent capacity", "percent capacity", "instrument hue degrees"))),
                    time_unit="day", emission_unit="µL/kg/h", parameter_reference_temperature_k=tomato.Tref,
                    source_unit_caveat="Eq.2 requires Vmax to scale concentration; the paper's Table 2 adds a per-day label. Equations are retained and the source-unit ambiguity is not silently resolved by changing them.",
                    parameter_source=config.parameter_source, lower=lower, upper=upper, distributions=distributions,
                    initial_state_source=config.initial_state_source if adapter.reference else "Protected tomato model: positive gas seed, sampled fclim_0, fixed hue/enzyme initials",
                    storage_temperature_k=config.storage_temperature_k, external_ethylene_mol_m3=config.external_ethylene_mol_m3,
                    gas_temperature_k=config.gas_temperature_k, gas_pressure_pa=config.gas_pressure_pa,
                    solver=config.solver, rtol=config.rtol, atol=config.atol, seed=config.seed if rng is None else None,
                    rng_initial_state=rng_state, trajectories=trajectories, context=dict(context),
                    software=runtime_provenance("gwanpua2018_ode_parameter_sampling.py"),
                    warning="Designed parameter scenarios, not confidence intervals or independent experimental samples.",
                    temperature_scope="Frozen tomato: 25 C only. Avocado reference calibrated at 5, 10, 20 C; other temperatures are extrapolations, not validated transfers.",
                    emission_definition="Gwanpua Eq. 4: negligible measurement-jar ethylene; not net diffusion under the storage atmosphere.",
                    conversion="nmol/kg/s * 3600 * 8.314462618 * gas_temperature_k / gas_pressure_pa",
                    ode_gas_constant="Protected equations retain original R=8.314; output-volume conversion uses specified precise R.")
    accepted = sum(item["validity"] == "accepted" for item in trajectories)
    diagnostics = pd.DataFrame([dict(attempted=count, accepted=accepted, rejected=count-accepted,
                                     exported_rows=len(rows), time_points=len(times))])
    return GenerationResult(pd.DataFrame(rows, columns=COLUMNS), pd.DataFrame(records), settings, diagnostics)


if __name__ == "__main__":
    print("Imports passed. This file provides reusable functions; running it alone does not generate data.")
    print("For the runnable example, open synthetic_data/Gwanpua2018_HassEthylene_MonteCarlo.ipynb and choose Run All.")
    print("Use the project .venv interpreter.")
