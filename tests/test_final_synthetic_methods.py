"""Final-review regressions for scientific inputs and independent ODE limits."""
from dataclasses import replace
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
import nbformat

from synthetic_data import gwanpua2018_ode_parameter_sampling as sampling
from synthetic_data import notebook_workflow as workflow
from synthetic_data.synthetic_data_io import EMISSION, convert_emission, uncertainty_sd, validate_data, validate_metadata
from test_synthetic_data import avocado_config, context, fixture, tomato_config
from test_standalone_generators import GAUSSIAN, ODE, run_notebook


class ScientificInputTests(unittest.TestCase):
    def test_complex_times_are_not_silently_projected_to_real(self):
        with self.assertRaises(ValueError):
            sampling.ModelAdapter(tomato_config()).validate_times(np.array([0., 1. + 2.j]))

    def test_complex_parameters_are_not_silently_projected_to_real(self):
        adapter = sampling.ModelAdapter(tomato_config())
        parameters = np.array([.17, .98, .45, .03, .25], dtype=complex) + 1.j
        with self.assertRaises(ValueError):
            adapter.simulate(parameters, [0., 1.])

    def test_complex_bounds_and_initial_conditions_are_rejected(self):
        config = avocado_config()
        for changes in [dict(lower=np.asarray(config.lower, complex) + 1.j),
                        dict(initial_state=np.asarray(config.initial_state, complex) + 1.j)]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                sampling.generate([0., 1.], replace(config, **changes), context=context())
        with self.assertRaises(ValueError):
            sampling.reference_initial_conditions(np.asarray(config.lower, complex) + 1.j,
                                                   storage_temperature_k=293.15)

    def test_complex_scalar_conditions_are_rejected(self):
        for changes in [dict(gas_pressure_pa=np.complex128(101325. + 1.j)),
                        dict(external_ethylene_mol_m3=np.complex128(1.j))]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                sampling.ModelAdapter(replace(avocado_config(), **changes))

    def test_complex_reporting_conditions_are_rejected(self):
        for changes in [dict(gas_temperature_k=np.array([298.15 + 1.j])),
                        dict(gas_pressure_pa=np.array([101325. + 1.j]))]:
            conditions = dict(gas_temperature_k=298.15, gas_pressure_pa=101325.)
            conditions.update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                convert_emission([1.], "nmol/kg/s", **conditions)

    def test_sd_is_not_a_boolean_measurement(self):
        for value in [True, np.bool_(False)]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                uncertainty_sd(value, "SD")

    def test_complex_sample_count_is_not_treated_as_replicates(self):
        with self.assertRaises(ValueError):
            uncertainty_sd(2., "SE", sample_size=np.complex128(3 + 2.j), se_conversion_justified=True)

    def test_block_size_is_a_positive_integer(self):
        for block in [0, -1, 2.5, True]:
            with self.subTest(block=block), self.assertRaises(ValueError):
                workflow.requested_rows(block)

    def test_dates_and_durations_are_not_silently_treated_as_numeric_days(self):
        data, _ = fixture()
        for times in [pd.date_range("2026-01-01", periods=3), pd.to_timedelta([0, 3, 9], unit="days")]:
            candidate = data.copy()
            candidate["Time (days)"] = times
            with self.subTest(dtype=str(candidate["Time (days)"].dtype)), self.assertRaises(ValueError):
                validate_data(candidate)


class NotebookMathematicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tomato = run_notebook(ODE)
        cls.avocado = run_notebook(ODE, [('MODEL = "tomato"', 'MODEL = "avocado"')])

    def test_complex_or_overflowing_parameters_never_reach_solver(self):
        for namespace in [self.tomato, self.avocado]:
            invalid = [namespace["center"].astype(complex) + 1.j,
                       np.array([1., 1e308, 1e308, 1e308, .25])]
            for parameters in invalid:
                with self.subTest(model=namespace["MODEL"]), patch.dict(
                    namespace, solve_ivp=lambda *args, **kwargs: self.fail("Invalid input reached solver")
                ), self.assertRaises((ValueError, FloatingPointError)):
                    namespace["simulate"](parameters)

    def test_zero_gas_limit_matches_closed_form_color_and_firmness(self):
        # These analytical fixtures test the equations, not a replacement biological scenario.
        for namespace in [self.tomato, self.avocado]:
            with patch.dict(namespace, GAS_SEED=0., reference_initial_gas=0.):
                states, emission, hue = namespace["simulate"](namespace["center"])
            np.testing.assert_allclose(emission, 0., atol=1e-13)
            np.testing.assert_allclose(states[0], 0., atol=1e-13)
            np.testing.assert_allclose(states[1], states[1, 0], atol=1e-12)
            expected_hue = namespace["endpoint"] + (hue[0] - namespace["endpoint"]) * np.exp(
                -.0021 * 1.4 * namespace["times"])
            np.testing.assert_allclose(hue, expected_hue, rtol=3e-8, atol=1e-7)
            if namespace["MODEL"] == "avocado":
                expected_firmness = 5. + (64.3 - 5.) * np.exp(-.0045 * .5 * namespace["times"])
                np.testing.assert_allclose(states[4], expected_firmness, rtol=3e-8, atol=1e-7)

    def test_derivatives_match_independent_paper_calculations(self):
        for namespace in [self.tomato, self.avocado]:
            callbacks = []
            solver = namespace["solve_ivp"]
            def capture(rhs, *args, **kwargs):
                callbacks.append(rhs)
                return solver(rhs, *args, **kwargs)
            with patch.dict(namespace, solve_ivp=capture):
                namespace["simulate"](namespace["center"])
            p = namespace["center"]
            rates = p[1:4] if namespace["MODEL"] == "tomato" else p[1:]
            rates = rates * np.exp(-namespace["energies"] / 8.314 * (1 / namespace["temperature"] - 1 / 283.))
            gas, fraction, active, precursor, hue = .005, .3, 2., 98., 50.
            df = rates[1] * gas / (.016 + gas) * fraction * (1 - fraction)
            dc = p[0] * df - rates[0] * gas
            dh = -.0021 * active * (hue - namespace["endpoint"])
            if namespace["MODEL"] == "tomato":
                activation = rates[2] * precursor * gas / (.00047 + gas)
                state = [gas, fraction, active, precursor, hue]
                expected = [dc, df, activation, -activation, dh]
            else:
                soft_activation = rates[2] * 99.5 * gas / (.0019 + gas)
                activation = rates[3] * precursor * gas / (.00047 + gas)
                state = [gas, fraction, .5, 99.5, 64.3, active, precursor, hue]
                expected = [dc, df, soft_activation, -soft_activation,
                            -.0045 * .5 * (64.3 - 5.), activation, -activation, dh]
            np.testing.assert_allclose(callbacks[0](2., np.array(state)), expected, rtol=1e-13, atol=1e-13)

    def test_efflux_and_initial_gas_use_the_correct_units(self):
        for namespace in [self.tomato, self.avocado]:
            states, emission, _ = namespace["simulate"](namespace["center"])
            kd = namespace["center"][1] * np.exp(-19000. / 8.314 * (1 / namespace["temperature"] - 1 / 283.))
            # mol/m³ of fruit -> mol/kg/day -> nmol/kg/s -> µL/kg/h.
            expected = states[0] * kd / namespace["density"] / 86400. * 1e9
            expected *= 3600. * 8.314462618 * namespace["temperature"] / 101325.
            np.testing.assert_allclose(emission, expected, rtol=1e-14, atol=1e-14)
            self.assertAlmostEqual(emission[0], 2.2e-5 * 3600. * 8.314462618 * namespace["temperature"] / 101325., places=14)

    def test_large_noise_boundary_adjustments_are_counted(self):
        noise = run_notebook(GAUSSIAN, [("NOISE_FRACTION = 0.05", "NOISE_FRACTION = 0.5")])
        raw = noise["raw_responses"]
        self.assertGreater(noise["correction_counts"]["negative_emissions_clipped"], 0)
        self.assertGreater(noise["correction_counts"]["hues_wrapped"], 0)
        self.assertEqual(noise["correction_counts"]["negative_emissions_clipped"], np.sum(raw[:, 0] < 0))
        self.assertEqual(noise["correction_counts"]["hues_wrapped"], np.sum((raw[:, 1] < 0) | (raw[:, 1] >= 360)))
        np.testing.assert_array_equal(noise["synthetic_data"][:, 1], np.maximum(raw[:, 0], 0.))
        np.testing.assert_array_equal(noise["synthetic_data"][:, 2], raw[:, 1] % 360.)

    def test_fractional_percentage_noise_labels_keep_the_selected_value(self):
        noise = run_notebook(GAUSSIAN, [("NOISE_FRACTION = 0.05", "NOISE_FRACTION = 0.005")])
        self.assertIn("Selected SD: 0.5%", noise["ax"].get_legend_handles_labels()[1])
        self.assertIn("Selected 0.5%", noise["ax"].get_title())

    def test_noise_scale_is_a_real_finite_number(self):
        for invalid in ["True", "0.05 + 1j", "float('nan')", "float('inf')"]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                run_notebook(GAUSSIAN, [("NOISE_FRACTION = 0.05", f"NOISE_FRACTION = {invalid}")])

    def test_numerical_noise_overflow_is_not_exported_as_data(self):
        with self.assertRaises((ValueError, FloatingPointError)):
            run_notebook(GAUSSIAN, [("NOISE_FRACTION = 0.05", "NOISE_FRACTION = 1e307")])

    def test_hass_exposure_and_measurement_efflux_remain_distinct(self):
        config = replace(avocado_config(), external_ethylene_mol_m3=4e-5)
        adapter = sampling.ModelAdapter(config)
        p = np.asarray(config.lower)
        states, emission, initial = adapter.simulate(p, [0., 1., 2.])
        kd = 1.36 * np.exp(-19000. / 8.314 * (1 / 293.15 - 1 / 283.))
        derivative = adapter.reference["fruit_model"](0., initial, 293.15, 4e-5, *p)
        self.assertAlmostEqual(derivative[0] - p[0] * derivative[1], kd * (4e-5 - initial[0]), places=14)
        self.assertLess(initial[0], 4e-5)  # Storage diffusion initially brings gas into the fruit.
        self.assertGreater(emission[0], 0)  # Jar efflux still uses Eq. 4 after removal from storage.
        expected = states[0] * kd * 1e9 / (86400. * 956.) * 3600. * 8.314462618 * 293.15 / 101325.
        np.testing.assert_allclose(emission, expected, rtol=1e-13)

    def test_failed_reruns_do_not_leave_a_stale_or_partial_public_array(self):
        root = Path(__file__).resolve().parents[1]
        gaussian = run_notebook(GAUSSIAN)
        for filename, prior, replacements, error in [
            (GAUSSIAN, gaussian, [("NOISE_FRACTION = 0.05", "NOISE_FRACTION = 1e307")], FloatingPointError),
            (GAUSSIAN, gaussian, [("[0.,  0., 65.38]", "[0., np.nan, 65.38]")], AssertionError),
            (ODE, self.tomato, [('MODEL = "tomato"', 'MODEL = "unknown"')], ValueError),
            (ODE, self.tomato, [("    state_array[trajectory] = states", "    state_array[trajectory] = states\n    raise RuntimeError('intentional mid-generation failure')")], RuntimeError),
        ]:
            namespace = dict(prior)
            source = "\n".join(c.source for c in nbformat.read(root / "synthetic_data" / filename, as_version=4).cells if c.cell_type == "code")
            for before, after in replacements:
                self.assertIn(before, source)
                source = source.replace(before, after)
            output = io.StringIO()
            with self.subTest(file=filename, error=error.__name__):
                with redirect_stdout(output), self.assertRaises(error):
                    exec(compile(source, filename, "exec"), namespace)
                self.assertIsNone(namespace["synthetic_data"])
                self.assertNotIn("SUCCESS", output.getvalue())

    def test_gas_respects_the_integrated_production_bound(self):
        for namespace in [self.tomato, self.avocado]:
            states = namespace["state_array"]
            # In air, C + cumulative diffusive loss = C0 + V * (f - f0).
            # Nonnegative loss and f <= 1 therefore impose this upper bound.
            bound = states[:, 0, 0] + namespace["sampled_parameters"][:, 0] * (1 - states[:, 1, 0])
            self.assertTrue((states[:, 0, :] <= bound[:, None] + 1e-8).all())
            self.assertTrue((np.diff(states[:, 1, :], axis=1) >= -1e-8).all())


class WorkflowProvenanceTests(unittest.TestCase):
    def test_compatibility_inputs_preserve_observations_and_unknowns(self):
        data, metadata = workflow.tomato_inputs()
        np.testing.assert_array_equal(data["Time (days)"], [0, 3, 5, 7, 9])
        np.testing.assert_array_equal(data[EMISSION], [0, 1, 11, 29, 10])
        self.assertTrue(data["Std Dev"].isna().all())
        self.assertTrue(metadata.genotype.eq("unknown").all())
        validate_metadata(data, metadata)
        data.loc[0, EMISSION] = 999.
        repeated, _ = workflow.tomato_inputs()
        self.assertEqual(repeated.loc[0, EMISSION], 0.)

    def test_notebook_provenance_ignores_outputs_but_tracks_source_and_proposals(self):
        root = Path(__file__).resolve().parents[1]
        result = sampling.generate([0., 3.], tomato_config(trajectories=2), context=context())
        with tempfile.TemporaryDirectory(dir=root / "tmp") as directory, patch.object(workflow, "ROOT", Path(directory)):
            path = Path(directory) / "synthetic_data/fixture.ipynb"
            path.parent.mkdir()
            notebook = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell("x = 1")])
            nbformat.write(notebook, path)
            workflow.record_notebook_provenance(result, "fixture.ipynb", 2026)
            first = result.settings["notebook_source_sha256"]
            notebook.cells[0].execution_count = 7
            notebook.cells[0].outputs = [nbformat.v4.new_output("stream", name="stdout", text="different output")]
            nbformat.write(notebook, path)
            workflow.record_notebook_provenance(result, "fixture.ipynb", 2026)
            self.assertEqual(result.settings["notebook_source_sha256"], first)
            self.assertTrue(result.records.seed.eq(2026).all())
            self.assertEqual([t["proposal_index"] for t in result.settings["trajectories"]], [0, 1])
            notebook.cells[0].source = "x = 2"
            nbformat.write(notebook, path)
            workflow.record_notebook_provenance(result, "fixture.ipynb", 2026)
            self.assertNotEqual(result.settings["notebook_source_sha256"], first)


if __name__ == "__main__":
    unittest.main()
