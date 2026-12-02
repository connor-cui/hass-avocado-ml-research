"""Scientific contract tests using small, explicitly fictional in-memory fixtures.

Run from the project root with PYTHONDONTWRITEBYTECODE=1. No pytest dependency,
calibration, network calls, real-data exports, or external temporary files.
"""
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from synthetic_data.synthetic_data_io import (COLUMNS, EMISSION, R_GAS, convert_emission,
                               inside_project, read_table, uncertainty_sd,
                               validate_data, validate_metadata, write_result)
try:
    from synthetic_data import gaussian_observation_noise as gaussian
except ImportError:
    gaussian = None  # Standalone API retired; current generator is the self-contained notebook.
from synthetic_data import gwanpua2018_ode_parameter_sampling as mechanistic
from model import ethylene_model_core as core


def fixture():
    # Unit-test values only: these are NOT tomato experimental measurements.
    data = pd.DataFrame([["fixture-fruit", 2., np.nan, 5., 25., .2, "UNIT TEST", "fixture.png"],
                         ["fixture-fruit", 0., np.nan, 0., 25., 0., "UNIT TEST", None],
                         ["fixture-fruit", 1., np.nan, np.nan, 25., np.nan, "UNIT TEST", None]], columns=COLUMNS)
    meta = pd.DataFrame([dict(source_record_id=f"fixture-{i}", study_id="fixture-study", group_id="fixture-group",
                              leakage_group="fixture-lineage", cultivar="unknown", genotype="unknown", treatment="unknown",
                              time_origin="after_harvest", temperature_role="fruit_storage", partition="train",
                              source_status="measured", image_match_level="representative_same_day" if i == 0 else "none",
                              error_kind="SD" if i < 2 else "none") for i in range(3)])
    return data, meta


def context():
    return dict(Fruit="reference scenario", study_id="test", group_id="test", leakage_group="same-calibration",
                cultivar="unknown", genotype="unknown", treatment="air", time_origin="after_harvest",
                temperature_role="fruit_storage", partition="unassigned", Reference="UNIT TEST; no measured observations")


def tomato_config(**changes):
    p = core.FITTED_PARAMETERS
    config = mechanistic.SamplingConfig(model="tomato_five_state", lower=tuple(.95*p), upper=tuple(1.05*p),
                distributions=("loguniform",)*4+("uniform",), parameter_source="Existing fit ±5%; designed test range",
                storage_temperature_k=298.15, external_ethylene_mol_m3=0., gas_temperature_k=298.15,
                gas_pressure_pa=101325., trajectories=3)
    return replace(config, **changes)


def avocado_config(**changes):
    p = (.49, 1.36, .35, .09, .10)
    config = mechanistic.SamplingConfig(model="avocado_eight_state", lower=p, upper=p,
                distributions=("uniform",)*5, parameter_source="Reference starting rates, not fitted tomato estimates",
                storage_temperature_k=293.15, external_ethylene_mol_m3=0., gas_temperature_k=293.15,
                gas_pressure_pa=101325., initial_state=mechanistic.reference_initial_conditions(p, storage_temperature_k=293.15),
                initial_state_source="Protected avocado reference initials; fixture", trajectories=2)
    return replace(config, **changes)


class UnitsAndSchemaTests(unittest.TestCase):
    def test_all_specified_conversion_factors(self):
        for unit, expected in [("nL/g/h", 1.), ("µL/kg/s", 3600.), ("nL/kg/h", .001),
                               ("µL/g/h", 1000.), ("µL/kg/h", 1.), ("uL/kg/h", 1.), ("μL/kg/h", 1.)]:
            with self.subTest(unit=unit):
                np.testing.assert_allclose(convert_emission([1., np.nan], unit), [expected, np.nan])
        converted = convert_emission(1., "nmol/kg/s", gas_temperature_k=293.15, gas_pressure_pa=101325.)
        self.assertAlmostEqual(float(converted), 86.59842071828393, places=10)

    def test_molar_conversion_requires_reporting_conditions(self):
        for kwargs in [{}, {"gas_temperature_k": 293.15}, {"gas_temperature_k": -1, "gas_pressure_pa": 101325},
                       {"gas_temperature_k": 293.15, "gas_pressure_pa": 0}]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                convert_emission([1.], "nmol/kg/s", **kwargs)
        with self.assertRaises(ValueError):
            convert_emission([1.], "ppm")
        with self.assertRaises(ValueError):
            convert_emission([1., 2.], "nmol/kg/s", gas_temperature_k=[[293.15], [298.15]], gas_pressure_pa=101325.)

    def test_conversion_invalid_values_and_overflow(self):
        for bad in [[-1.], [np.inf]]:
            with self.assertRaises(ValueError):
                convert_emission(bad, "nL/g/h")
        with self.assertRaises(FloatingPointError):
            convert_emission([1e308], "µL/g/h")

    def test_sd_se_are_not_interchangeable(self):
        self.assertEqual(uncertainty_sd(2, "SD"), 2)
        self.assertEqual(uncertainty_sd(2, "SE", sample_size=9, se_conversion_justified=np.bool_(True)), 6)
        self.assertTrue(np.isnan(uncertainty_sd(np.nan, "none")))
        for kwargs in [{}, {"sample_size": 9}, {"sample_size": 9, "se_conversion_justified": "False"},
                       {"sample_size": 1.5, "se_conversion_justified": True}]:
            with self.assertRaises(ValueError):
                uncertainty_sd(2, "SE", **kwargs)
        with self.assertRaises(ValueError):
            uncertainty_sd(2, "unknown")

    def test_schema_missing_values_and_order(self):
        data, _ = fixture()
        result = validate_data(data)
        self.assertEqual(list(result.columns), COLUMNS)
        self.assertTrue(np.isnan(result.loc[2, EMISSION]))
        self.assertTrue(np.isnan(result.loc[2, "Std Dev"]))
        with self.assertRaises(ValueError):
            validate_data(data[COLUMNS[::-1]])
        for column, value in [(EMISSION, -1), ("Time (days)", np.nan), ("Temp (°C)", -273.15)]:
            broken = data.copy(); broken.loc[0, column] = value
            with self.subTest(column=column), self.assertRaises(ValueError):
                validate_data(broken)

    def test_reject_boolean_or_complex_measurements(self):
        data, _ = fixture()
        for value in [True, 2 + 1j]:
            broken = data.copy(); broken[EMISSION] = broken[EMISSION].astype(object)
            broken.loc[0, EMISSION] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_data(broken)

    def test_metadata_alignment_uses_positions_not_dataframe_index(self):
        data, meta = fixture(); data.index = [10, 20, 30]; meta.index = [50, 60, 70]
        result = validate_metadata(data, meta)
        self.assertEqual(list(result.index), [0, 1, 2])
        self.assertEqual(result.source_record_id.iloc[0], "fixture-0")

    def test_group_identity_and_partition_integrity(self):
        data, meta = fixture()
        for column, value in [("cultivar", "different"), ("genotype", "mutant"), ("treatment", "different"),
                              ("time_origin", "after_breaker"), ("partition", "test"), ("temperature_role", "greenhouse")]:
            broken = meta.copy(); broken.loc[1, column] = value
            with self.subTest(column=column), self.assertRaises(ValueError):
                validate_metadata(data, broken)
        broken = meta.copy(); broken.loc[1, "source_record_id"] = broken.loc[0, "source_record_id"]
        with self.assertRaises(ValueError):
            validate_metadata(data, broken)

    def test_shared_image_cannot_cross_partitions(self):
        data, meta = fixture()
        data.loc[1, "Image"] = "fixture.png"
        meta.loc[1, ["group_id", "leakage_group", "partition", "image_match_level"]] = ["other", "other", "test", "same_fruit"]
        with self.assertRaises(ValueError):
            validate_metadata(data, meta)
        data.loc[1, "Image"] = str(ROOT / "FIXTURE.png")
        with self.assertRaises(ValueError):
            validate_metadata(data, meta)


class GaussianTests(unittest.TestCase):
    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_reproducibility_schema_order_and_missingness(self):
        data, meta = fixture()
        original = data.copy(deep=True)
        a = gaussian.generate(data, gaussian.NoiseConfig(replicates=4), metadata=meta)
        b = gaussian.generate(data, gaussian.NoiseConfig(replicates=4), metadata=meta)
        pd.testing.assert_frame_equal(a.data, b.data)
        pd.testing.assert_frame_equal(a.records, b.records)
        pd.testing.assert_frame_equal(data, original)
        self.assertEqual(list(a.data.columns), COLUMNS)
        self.assertEqual(a.data[EMISSION].isna().sum(), 4)
        self.assertTrue(a.data["Std Dev"].isna().all())
        self.assertTrue(a.data.Image.isna().all())
        for _, trajectory in a.records.groupby("trajectory_id"):
            self.assertTrue(trajectory.original_time.is_monotonic_increasing)
        linked = a.records.loc[a.records.original_image.notna()]
        self.assertTrue(linked.image_match_level.eq("representative_same_day").all())
        self.assertTrue(a.records.partition.eq("train").all())
        self.assertTrue(a.records.source_status.eq("augmented").all())

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_known_sd_takes_precedence_over_assumed_sigma(self):
        data, meta = fixture()
        result = gaussian.generate(data, gaussian.NoiseConfig(assumed_sigma=100), metadata=meta)
        self.assertTrue(result.records.loc[result.records.source_record_id.eq("fixture-0"), "sigma"].eq(.2).all())

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_missing_sd_needs_explicit_assumption(self):
        data, meta = fixture(); data.loc[0, "Std Dev"] = np.nan
        with self.assertRaises(ValueError):
            gaussian.generate(data, gaussian.NoiseConfig(), metadata=meta)
        result = gaussian.generate(data, gaussian.NoiseConfig(assumed_relative_sigma=.02), metadata=meta)
        self.assertTrue(result.records.loc[result.records.source_record_id.eq("fixture-0"), "sigma"].eq(.1).all())

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_published_se_is_preserved_and_converted_only_explicitly(self):
        data, meta = fixture(); meta.loc[0, "error_kind"] = "SE"
        meta["sample_size"] = 4; meta["se_conversion_justified"] = True
        result = gaussian.generate(data, gaussian.NoiseConfig(), metadata=meta)
        row = result.records.loc[result.records.source_record_id.eq("fixture-0")].iloc[0]
        self.assertEqual(row.published_error_kind, "SE")
        self.assertEqual(row.published_error, .2)
        self.assertEqual(row.sigma, .4)

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_negative_rejection_clipping_and_zero_policies(self):
        data, meta = fixture(); data.loc[1, "Std Dev"] = 1.
        cfg = gaussian.NoiseConfig(replicates=100, seed=91)
        rejected = gaussian.generate(data, cfg, metadata=meta)
        clipped = gaussian.generate(data, replace(cfg, negative_policy="clip"), metadata=meta)
        self.assertGreater(rejected.records.validity.eq("negative_rejected").sum(), 0)
        self.assertEqual(len(rejected.records), 300)
        self.assertEqual(len(clipped.data), 300)
        self.assertTrue(clipped.data[EMISSION].dropna().ge(0).all())
        self.assertTrue(rejected.records.loc[rejected.records.validity.eq("negative_rejected"), "output_row"].isna().all())
        preserved = gaussian.generate(data, replace(cfg, zero_policy="preserve"), metadata=meta)
        self.assertEqual(preserved.records.validity.eq("known_zero_preserved").sum(), 100)

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_gaussian_distribution_away_from_boundary(self):
        data, meta = fixture(); data, meta = data.iloc[:1], meta.iloc[:1]
        result = gaussian.generate(data, gaussian.NoiseConfig(replicates=2000, seed=321), metadata=meta)
        delta = result.data[EMISSION].to_numpy() - 5.
        self.assertLess(abs(delta.mean()), .015)
        self.assertLess(abs(delta.std(ddof=1) - .2), .012)

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_no_recursive_or_held_out_augmentation(self):
        data, meta = fixture()
        meta.loc[0, "source_status"] = "simulated"
        with self.assertRaises(ValueError):
            gaussian.generate(data, gaussian.NoiseConfig(), metadata=meta)
        meta["source_status"] = "measured"; meta["partition"] = "test"
        with self.assertRaises(ValueError):
            gaussian.generate(data, gaussian.NoiseConfig(), metadata=meta)
        meta["partition"] = "unassigned"
        result = gaussian.generate(data, gaussian.NoiseConfig(purpose="robustness"), metadata=meta)
        self.assertTrue(result.records.partition.eq("unassigned").all())

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_external_rng_state_can_replay_the_run(self):
        data, meta = fixture()
        rng = np.random.default_rng(731)
        rng.normal(size=13)
        first = gaussian.generate(data, gaussian.NoiseConfig(seed=1), rng=rng, metadata=meta)
        replay_rng = np.random.default_rng()
        replay_rng.bit_generator.state = first.settings["rng_initial_state"]
        second = gaussian.generate(data, gaussian.NoiseConfig(seed=2), rng=replay_rng, metadata=meta)
        pd.testing.assert_frame_equal(first.data, second.data)
        self.assertIsNone(first.settings["seed"])

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_preflight_failure_does_not_consume_rng(self):
        data, meta = fixture(); data.loc[0, "Std Dev"] = np.nan
        rng = np.random.default_rng(3)
        state = json.dumps(rng.bit_generator.state)
        with self.assertRaises(ValueError):
            gaussian.generate(data, gaussian.NoiseConfig(), rng=rng, metadata=meta)
        self.assertEqual(state, json.dumps(rng.bit_generator.state))

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_training_uses_only_training_groups(self):
        data, meta = fixture()
        meta.loc[1:, "group_id"] = "held-out"
        meta.loc[1:, "leakage_group"] = "held-out"
        meta.loc[1:, "partition"] = "validation"
        result = gaussian.generate(data, gaussian.NoiseConfig(replicates=2), metadata=meta)
        self.assertEqual(len(result.data), 2)
        self.assertEqual(result.settings["excluded_partition_rows"], 2)
        self.assertTrue(result.records.source_record_id.eq("fixture-0").all())

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_all_missing_measurements_stay_missing(self):
        data, meta = fixture(); data[EMISSION] = np.nan; data["Std Dev"] = np.nan
        result = gaussian.generate(data, gaussian.NoiseConfig(), metadata=meta)
        self.assertTrue(result.data[EMISSION].isna().all())
        self.assertTrue(result.records.validity.eq("missing_input_preserved").all())
        self.assertTrue(result.diagnostics.observed_mean.isna().all())

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_zero_preservation_is_explicit_policy_not_imputed_sd(self):
        data, meta = fixture(); data.loc[1, "Std Dev"] = np.nan
        result = gaussian.generate(data, gaussian.NoiseConfig(zero_policy="preserve"), metadata=meta)
        zero = result.records.loc[result.records.source_record_id.eq("fixture-1")]
        self.assertTrue(zero.published_error.isna().all())
        self.assertTrue(zero.sigma_source.eq("explicit_known_zero_preservation_policy").all())
        self.assertTrue(zero.validity.eq("known_zero_preserved").all())

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_all_negative_draws_can_produce_empty_output_with_provenance(self):
        data, meta = fixture(); data, meta = data.iloc[:1].copy(), meta.iloc[:1].copy()
        data.loc[0, "Std Dev"] = 20.
        result = gaussian.generate(data, gaussian.NoiseConfig(replicates=1, seed=4), metadata=meta)
        self.assertTrue(result.data.empty)
        self.assertEqual(result.records.validity.iloc[0], "negative_rejected")
        self.assertEqual(result.diagnostics.rejected.iloc[0], 1)
        self.assertTrue(np.isnan(result.diagnostics.generated_mean.iloc[0]))


class MechanisticTests(unittest.TestCase):
    def test_tomato_parity_and_precise_volume_conversion(self):
        cfg = tomato_config(); adapter = mechanistic.ModelAdapter(cfg)
        times = np.array([0., .7, 3., 5., 9.]); p = core.FITTED_PARAMETERS
        states, emission, initial = adapter.simulate(p, times)
        expected_states, legacy_emission = core.simulate(p, times)
        np.testing.assert_array_equal(states, expected_states)
        np.testing.assert_allclose(emission, legacy_emission * R_GAS / core.R, rtol=1e-14)
        np.testing.assert_allclose(states[:, 0], initial)
        np.testing.assert_allclose(states[2] + states[3], 100, atol=1e-5)

    def test_avocado_eight_states_and_original_function_parity(self):
        cfg = avocado_config(); adapter = mechanistic.ModelAdapter(cfg)
        times = np.array([0., .2, 2., 5., 8.]); p = np.asarray(cfg.lower)
        states, emission, initial = adapter.simulate(p, times)
        direct = mechanistic.solve_ivp(adapter.reference["fruit_model"], (0., 8.), initial, t_eval=times,
                       args=(cfg.storage_temperature_k, cfg.external_ethylene_mol_m3, *p),
                       rtol=cfg.rtol, atol=cfg.atol, method=cfg.solver)
        np.testing.assert_array_equal(states, direct.y)
        self.assertEqual(states.shape, (8, 5))
        self.assertTrue(np.all(emission >= 0))
        np.testing.assert_allclose(states[2] + states[3], 100., atol=1e-5)
        np.testing.assert_allclose(states[5] + states[6], 100., atol=1e-5)

    def test_seeded_scenarios_and_bounds(self):
        cfg = tomato_config(trajectories=8)
        a = mechanistic.generate([0, 2, 5, 9], cfg, context=context())
        b = mechanistic.generate([0, 2, 5, 9], cfg, context=context())
        pd.testing.assert_frame_equal(a.data, b.data)
        self.assertEqual(a.diagnostics.accepted.iloc[0], 8)
        vectors = np.array([list(item["parameters"].values()) for item in a.settings["trajectories"]])
        self.assertTrue((vectors >= cfg.lower).all() and (vectors <= cfg.upper).all())
        self.assertGreater(np.ptp(a.data.loc[a.data["Time (days)"].eq(5), EMISSION]), 0)
        self.assertTrue(a.records.leakage_group.eq("same-calibration").all())
        self.assertTrue(a.records.partition.eq("unassigned").all())
        self.assertTrue(a.data["Ethylene (ppm)"].isna().all())
        self.assertTrue(a.data["Std Dev"].isna().all())

    def test_failed_solver_is_retained_without_redraw(self):
        cfg = avocado_config(trajectories=3)
        failure = SimpleNamespace(success=False, message="intentional test failure")
        with patch.object(mechanistic, "solve_ivp", return_value=failure):
            result = mechanistic.generate([0, 2], cfg, context=context())
        self.assertTrue(result.data.empty)
        self.assertEqual(result.diagnostics.rejected.iloc[0], 3)
        self.assertEqual(len(result.settings["trajectories"]), 3)
        self.assertIn("intentional test failure", result.settings["trajectories"][0]["error"])

    def test_nonfinite_and_nonphysical_solvers_are_rejected(self):
        cfg = avocado_config()
        for states in [np.full((8, 2), np.nan), np.full((8, 2), -1.), np.ones((7, 2)), np.array([])]:
            fake = SimpleNamespace(success=True, message="", t=np.array([0., 2.]), y=states)
            with patch.object(mechanistic, "solve_ivp", return_value=fake):
                result = mechanistic.generate([0, 2], cfg, context=context())
            self.assertEqual(result.diagnostics.rejected.iloc[0], 2)

    def test_conditions_and_time_boundaries(self):
        for changes in [dict(storage_temperature_k=193.15), dict(external_ethylene_mol_m3=.1),
                        dict(gas_pressure_pa=0), dict(initial_state=(1,)*5), dict(solver="bad")]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                mechanistic.ModelAdapter(tomato_config(**changes))
        adapter = mechanistic.ModelAdapter(tomato_config())
        for times in [[], [1, 1], [3, 2], [-1, 0], [0, np.nan], [0, 10]]:
            with self.subTest(times=times), self.assertRaises(ValueError):
                adapter.simulate(core.FITTED_PARAMETERS, times)
        for times in [[0], [2], [1, 4]]:
            states, _, _ = adapter.simulate(core.FITTED_PARAMETERS, times)
            self.assertEqual(states.shape, (5, len(times)))

    def test_parameter_and_partition_rejection(self):
        cfg = tomato_config()
        for change in [dict(lower=(-1,)*5), dict(upper=(1,)*5), dict(distributions=("normal",)*5),
                       dict(trajectories=0), dict(parameter_source="")]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                mechanistic.generate([0, 1], replace(cfg, **change), context=context())
        with self.assertRaises(ValueError):
            mechanistic.generate([0, 1], cfg, context=dict(context(), partition="test"))
        with self.assertRaises(ValueError):
            mechanistic.generate([0, 1], cfg, context=dict(context(), temperature_role="tissue_preservation"))

    def test_solver_incomplete_time_grid_rejected(self):
        fake = SimpleNamespace(success=True, message="stopped early", t=np.array([0.]), y=np.ones((8, 1)))
        with patch.object(mechanistic, "solve_ivp", return_value=fake):
            result = mechanistic.generate([0, 2], avocado_config(), context=context())
        self.assertEqual(result.diagnostics.rejected.iloc[0], 2)

    def test_enzyme_conservation_and_hue_bound_checks(self):
        cfg = avocado_config()
        y0 = np.asarray(cfg.initial_state)
        for state, bad in [(2, y0[2] + 1), (7, y0[7] + 1), (1, 1.1)]:
            y = np.tile(y0[:, None], (1, 2)); y[state, 1] = bad
            fake = SimpleNamespace(success=True, message="", t=np.array([0., 2.]), y=y)
            with patch.object(mechanistic, "solve_ivp", return_value=fake):
                result = mechanistic.generate([0, 2], cfg, context=context())
            self.assertEqual(result.diagnostics.rejected.iloc[0], 2)

    def test_extreme_rates_are_rejected_before_solver(self):
        cfg = tomato_config(lower=(1e308, 1e308, 1e308, 1e308, .2), upper=(1e308, 1e308, 1e308, 1e308, .2),
                            distributions=("uniform",)*5)
        with patch.object(core, "simulate", side_effect=AssertionError("solver must not run")):
            result = mechanistic.generate([0, 1], cfg, context=context())
        self.assertEqual(result.diagnostics.rejected.iloc[0], 3)

    def test_log_sampling_is_uniform_in_log_space(self):
        cfg = tomato_config(lower=(.1, .1, .1, .01, .1), upper=(1., 1., 1., .1, .5), trajectories=12)
        result = mechanistic.generate([0], cfg, context=context())
        vectors = np.array([list(item["parameters"].values()) for item in result.settings["trajectories"]])
        unit = np.random.default_rng(cfg.seed).random((12, 5))
        np.testing.assert_allclose(np.log(vectors[:, :4] / np.asarray(cfg.lower)[:4]) /
                                   np.log(np.asarray(cfg.upper)[:4] / np.asarray(cfg.lower)[:4]), unit[:, :4], atol=1e-14)
        np.testing.assert_allclose((vectors[:, 4] - .1) / .4, unit[:, 4], atol=1e-14)


class NumericalVerificationTests(unittest.TestCase):
    def test_cross_solver_agreement_for_both_models(self):
        # Independent algorithms at tighter tolerance check solver dependence.
        for config, parameters, times in [(tomato_config(), core.FITTED_PARAMETERS, np.linspace(0, 9, 91)),
                                         (avocado_config(), np.array([.49, 1.36, .35, .09, .10]), np.linspace(0, 14, 141))]:
            reference, emission_ref, _ = mechanistic.ModelAdapter(replace(config, solver="DOP853", rtol=1e-10, atol=1e-12)).simulate(parameters, times)
            for solver in ["LSODA", "Radau"]:
                with self.subTest(model=config.model, solver=solver):
                    states, emission, _ = mechanistic.ModelAdapter(replace(config, solver=solver, rtol=1e-10, atol=1e-12)).simulate(parameters, times)
                    np.testing.assert_allclose(states, reference, atol=2e-5, rtol=2e-5)
                    np.testing.assert_allclose(emission, emission_ref, atol=2e-5, rtol=2e-5)

    def test_gas_reporting_conditions_change_units_not_ode_states(self):
        config = tomato_config()
        original, emission, _ = mechanistic.ModelAdapter(config).simulate(core.FITTED_PARAMETERS, [0, 3, 9])
        revised, rescaled, _ = mechanistic.ModelAdapter(replace(config, gas_temperature_k=273.15, gas_pressure_pa=90000.)).simulate(core.FITTED_PARAMETERS, [0, 3, 9])
        np.testing.assert_array_equal(original, revised)
        np.testing.assert_allclose(rescaled / emission, (273.15 / 298.15) * (101325. / 90000.), rtol=1e-14)

    def test_reference_arrhenius_and_initial_efflux_across_paper_temperatures(self):
        for temperature in [278.15, 283.15, 293.15]:
            cfg = avocado_config(storage_temperature_k=temperature)
            initial = mechanistic.reference_initial_conditions(cfg.lower, storage_temperature_k=temperature)
            adapter = mechanistic.ModelAdapter(replace(cfg, initial_state=initial))
            ref = adapter.reference
            kd = ref["arrhenius_rate"](cfg.lower[1], ref["Eadiff"], temperature)
            self.assertAlmostEqual(ref["ethylene_efflux"](initial[0], kd), ref["phi_eff_0"], places=16)
            states, emission, _ = adapter.simulate(cfg.lower, np.linspace(0, 14, 29))
            self.assertTrue(np.isfinite(states).all() and np.isfinite(emission).all())

    def test_no_artificial_climacteric_peak_is_required(self):
        cfg = avocado_config()
        initial = list(cfg.initial_state); initial[0] = 0.
        states, emission, _ = mechanistic.ModelAdapter(replace(cfg, initial_state=tuple(initial),
            initial_state_source="Explicit zero-ethylene equilibrium fixture")).simulate(cfg.lower, [0, 1, 2])
        np.testing.assert_allclose(emission, 0., atol=1e-14)
        np.testing.assert_allclose(states[1], initial[1], atol=1e-14)


class ExportAndIntegrityTests(unittest.TestCase):
    def setUp(self):
        parent = ROOT / "tmp" / "test_synthetic_data"
        parent.mkdir(parents=True, exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix="contract-tests-", dir=parent)
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)

    def test_export_roundtrip_provenance_and_no_overwrite(self):
        result = mechanistic.generate([0., 3., 9.], tomato_config(), context=context())
        csv, manifest = write_result(result, self.directory, name="fixture-export")
        roundtrip = read_table(csv)
        self.assertEqual(list(roundtrip.columns), COLUMNS)
        np.testing.assert_allclose(roundtrip[EMISSION], result.data[EMISSION], equal_nan=True)
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(payload["schema"], COLUMNS)
        self.assertEqual(len(payload["records"]), 9)
        self.assertEqual(payload["canonical_emission_unit"], "µL/kg/h")
        self.assertEqual({r["leakage_group"] for r in payload["records"]}, {"same-calibration"})
        with self.assertRaises(FileExistsError):
            write_result(result, self.directory, name="fixture-export")

    def test_monte_carlo_export_preserves_states_parameters_and_conditions(self):
        result = mechanistic.generate([0, 3, 9], tomato_config(), context=context())
        _, manifest = write_result(result, self.directory, name="ode-test")
        settings = json.loads(manifest.read_text(encoding="utf-8"))["settings"]
        self.assertEqual(len(settings["trajectories"]), 3)
        self.assertEqual(len(settings["trajectories"][0]["states"]), 5)
        self.assertEqual(settings["gas_pressure_pa"], 101325.)
        self.assertEqual(settings["context"]["leakage_group"], "same-calibration")

    def test_write_guards(self):
        for destination in [ROOT.parent / "outside-test", ROOT / ".venv" / "bad", ROOT / ".." / "bad"]:
            with self.assertRaises(ValueError):
                inside_project(destination)
        result = mechanistic.generate([0., 3., 9.], tomato_config(), context=context())
        for name in ["../escape", "CON", "bad:name", "bad.", ""]:
            with self.assertRaises(ValueError):
                write_result(result, self.directory, name=name)
        result.records.loc[0, "output_row"] = 999
        with self.assertRaises(ValueError):
            write_result(result, self.directory, name="broken-manifest")

    def test_failed_manifest_creation_rolls_back_only_own_csv(self):
        result = mechanistic.generate([0., 3., 9.], tomato_config(), context=context())
        original_open = Path.open
        def fail_manifest(path, *args, **kwargs):
            if str(path).endswith(".manifest.json"):
                raise OSError("intentional manifest failure")
            return original_open(path, *args, **kwargs)
        with patch.object(Path, "open", fail_manifest), self.assertRaises(OSError):
            write_result(result, self.directory, name="failure-test")
        self.assertFalse((self.directory / "failure-test.csv").exists())
        self.assertFalse((self.directory / "failure-test.manifest.json").exists())

    def test_failed_export_preserves_existing_unrelated_file(self):
        marker = self.directory / "keep.txt"; marker.write_text("keep", encoding="utf-8")
        result = mechanistic.generate([0., 3., 9.], tomato_config(), context=context())
        write_result(result, self.directory, name="first")
        original = (self.directory / "first.csv").read_bytes()
        with self.assertRaises(FileExistsError):
            write_result(result, self.directory, name="first")
        self.assertEqual((self.directory / "first.csv").read_bytes(), original)
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_all_rejected_run_still_exports_failure_manifest(self):
        with patch.object(mechanistic, "solve_ivp", return_value=SimpleNamespace(success=False, message="fixture failure")):
            result = mechanistic.generate([0, 2], avocado_config(), context=context())
        csv, manifest = write_result(result, self.directory, name="all-rejected")
        self.assertEqual(list(read_table(csv).columns), COLUMNS)
        self.assertTrue(read_table(csv).empty)
        document = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(document["diagnostics"][0]["accepted"], 0)
        self.assertEqual(document["settings"]["trajectories"][0]["validity"], "rejected")
        self.assertEqual(document["settings"]["requested_times"], [0., 2.])

    def test_datetime_metadata_roundtrip(self):
        result = mechanistic.generate([0., 3.], tomato_config(), context=context())
        result.records["source_accessed"] = pd.Timestamp("2026-01-01T12:00:00Z")
        _, manifest = write_result(result, self.directory, name="date-metadata")
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(payload["records"][0]["source_accessed"], "2026-01-01T12:00:00+00:00")

    def test_csv_preserves_literal_na_identifiers(self):
        data, _ = fixture(); data["Fruit"] = "NA"; data["Reference"] = "NA"
        path = self.directory / "input.csv"; data.to_csv(path, index=False)
        loaded = read_table(path)
        self.assertTrue(loaded.Fruit.eq("NA").all())
        self.assertTrue(loaded.Reference.eq("NA").all())

    def test_runtime_and_generator_versions_are_recorded(self):
        result = mechanistic.generate([0., 3., 9.], tomato_config(), context=context())
        info = result.settings["software"]
        self.assertIn("scipy", info["packages"])
        self.assertEqual(info["source_sha256"]["gwanpua2018_ode_parameter_sampling.py"],
                         hashlib.sha256((ROOT / "synthetic_data/gwanpua2018_ode_parameter_sampling.py").read_bytes()).hexdigest())

    def test_xlsx_dependency_branch(self):
        with patch("synthetic_data.synthetic_data_io.importlib.util.find_spec", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "openpyxl"):
                read_table(self.directory / "absent.xlsx")

    def test_protected_hashes(self):
        # Scientific-source checks survive ordinary notebook output refreshes.
        # Task 2's byte hashes remain immutable historical evidence, not a ban
        # on the later, explicitly authorized Task 3 corrections.
        self.assertEqual(hashlib.sha256((ROOT / 'model/ethylene_model_core.py').read_bytes()).hexdigest(),
                         mechanistic.TOMATO_HASH)
        mechanistic.ModelAdapter(tomato_config())
        mechanistic.ModelAdapter(avocado_config())
        self.assertEqual(core.CANONICAL_DEFINITION_SHA256, mechanistic.TOMATO_DEFINITION_HASH)


if __name__ == "__main__":
    unittest.main(verbosity=2)
