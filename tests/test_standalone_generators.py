"""Numerical checks of the code users actually run in the method notebooks."""
from contextlib import redirect_stdout
import io
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import matplotlib
matplotlib.use("Agg")
import nbformat
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GAUSSIAN = "AugGuide_GaussianNoise_SyntheticData.ipynb"
ODE = "Gwanpua2018_HassEthylene_MonteCarlo.ipynb"
MEASURED = np.array([[0, 0, 65.38], [3, 1, 51.56], [5, 11, 33.72],
                     [7, 29, 23.38], [9, 10, 14.12]])


def run_notebook(name, replacements=()):
    notebook = nbformat.read(ROOT / "synthetic_data" / name, as_version=4)
    namespace = {"__name__": "__main__"}
    output = io.StringIO()
    with redirect_stdout(output), patch("matplotlib.pyplot.show"):
        for cell in notebook.cells:
            if cell.cell_type == "code":
                source = cell.source
                for old, new in replacements:
                    source = source.replace(old, new)
                exec(compile(source, name, "exec"), namespace)
    namespace["_stdout"] = output.getvalue()
    return namespace


class StandaloneGeneratorTests(unittest.TestCase):
    def test_monte_carlo_has_one_complete_code_cell(self):
        import ast
        notebook = nbformat.read(ROOT / "synthetic_data" / ODE, as_version=4)
        cells = [c for c in notebook.cells if c.cell_type == "code"]
        self.assertEqual(len(cells), 1)
        source = cells[0].source
        simulate = next(node for node in ast.parse(source).body
                        if isinstance(node, ast.FunctionDef) and node.name == "simulate")
        local_threshold = next(i for i, node in enumerate(simulate.body)
                               if isinstance(node, ast.Assign) and
                               any(isinstance(t, ast.Name) and t.id == "KM_HUE" for t in node.targets))
        callback = next(i for i, node in enumerate(simulate.body)
                        if isinstance(node, ast.FunctionDef) and node.name == "rhs")
        self.assertLess(local_threshold, callback)
        # Only installed numerical/plotting packages; no project or file dependencies.
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name.split(".")[0], {"numpy", "scipy", "matplotlib"})
            elif isinstance(node, ast.ImportFrom):
                self.assertIn(node.module.split(".")[0], {"numpy", "scipy", "matplotlib"})

    @classmethod
    def setUpClass(cls):
        cls.noise = run_notebook(GAUSSIAN)
        cls.tomato = run_notebook(ODE)
        cls.avocado = run_notebook(ODE, [('MODEL = "tomato"', 'MODEL = "avocado"')])

    def test_complete_arrays_and_measured_inputs(self):
        for data in [self.noise, self.tomato, self.avocado]:
            np.testing.assert_array_equal(data["original_data"], MEASURED)
            self.assertEqual(data["synthetic_data"].shape, (10000, 3))
            self.assertTrue(np.isfinite(data["synthetic_data"]).all())
            self.assertTrue((data["synthetic_data"][:, 1] >= 0).all())

    def test_monte_carlo_prints_only_final_success_and_size(self):
        for namespace in [self.tomato, self.avocado]:
            self.assertEqual(namespace["_stdout"].strip(),
                             "SUCCESS: synthetic_data contains 10,000 rows × 3 columns.")

    def test_hue_threshold_does_not_require_a_notebook_global(self):
        for namespace in [self.tomato, self.avocado]:
            self.assertNotIn("KM_HUE", namespace)
            # A missing or stale global must not affect the solver callback.
            for changes in [{}, {"KM_HUE": None}]:
                with patch.dict(namespace, changes):
                    states, emission, hue = namespace["simulate"](namespace["center"])
                np.testing.assert_allclose(states, namespace["baseline_states"])
                np.testing.assert_allclose(emission, namespace["baseline_emission"])
                np.testing.assert_allclose(hue, namespace["baseline_hue"])

    def test_noise_equation_scale_and_lineage(self):
        n = self.noise
        originals = MEASURED[n["source_row_ids"]]
        expected = originals[:, 1:] * (1 + n["relative_noise"])
        expected[:, 0] = np.maximum(expected[:, 0], 0)
        expected[:, 1] %= 360
        np.testing.assert_array_equal(n["synthetic_data"][:, 1:], expected)
        np.testing.assert_array_equal(n["synthetic_data"][:, 0], originals[:, 0])
        np.testing.assert_array_equal(np.bincount(n["source_row_ids"]), [2000]*5)
        np.testing.assert_array_equal(n["copy_ids"], np.repeat(np.arange(2000), 5))
        self.assertLess(abs(n["relative_noise"].mean()), .002)
        self.assertAlmostEqual(n["relative_noise"].std(), .05, delta=.002)
        self.assertTrue((n["synthetic_data"][n["source_row_ids"] == 0, 1] == 0).all())
        repeated = run_notebook(GAUSSIAN)
        np.testing.assert_array_equal(n["synthetic_data"], repeated["synthetic_data"])
        zero = run_notebook(GAUSSIAN, [("NOISE_FRACTION = 0.05", "NOISE_FRACTION = 0.0")])
        np.testing.assert_array_equal(zero["synthetic_data"], originals)

    def test_tomato_parity_with_frozen_core(self):
        from model import ethylene_model_core as model
        n = self.tomato
        np.testing.assert_array_equal(n["center"], model.FITTED_PARAMETERS)
        for p in [n["center"], n["sampled_parameters"][0]]:
            actual, emission, hue = n["simulate"](p)
            states, legacy_emission = model.simulate(p, n["times"])
            np.testing.assert_allclose(actual, states, rtol=2e-7, atol=1e-8)
            # Reporting uses precise R; the protected ODE retains rounded R.
            np.testing.assert_allclose(emission, legacy_emission * n["R_REPORT"] / model.R,
                                       rtol=2e-7, atol=1e-8)
            np.testing.assert_array_equal(hue, actual[4])

    def test_avocado_parity_with_reference_adapter(self):
        from synthetic_data.gwanpua2018_ode_parameter_sampling import (
            ModelAdapter, SamplingConfig, reference_initial_conditions,
        )
        n = self.avocado
        initial = reference_initial_conditions(n["center"], storage_temperature_k=n["temperature"])
        config = SamplingConfig(model="avocado_eight_state", lower=tuple(n["center"]*.9),
            upper=tuple(n["center"]*1.1), distributions=("uniform",)*5,
            parameter_source="Table 2 local scenarios", storage_temperature_k=n["temperature"],
            external_ethylene_mol_m3=0., gas_temperature_k=n["temperature"], gas_pressure_pa=101325.,
            initial_state=initial, initial_state_source="Table 2")
        adapter = ModelAdapter(config)
        for p in [n["center"], n["sampled_parameters"][0]]:
            actual, emission, _ = n["simulate"](p)
            expected, rate, _ = adapter.simulate(p, n["times"])
            np.testing.assert_allclose(actual, expected, rtol=2e-7, atol=1e-8)
            np.testing.assert_allclose(emission, rate, rtol=2e-7, atol=1e-8)

    def test_scenarios_keep_parameters_states_and_rows_aligned(self):
        for n in [self.tomato, self.avocado]:
            draws = np.random.default_rng(n["SEED"]).uniform(.9, 1.1, (100, 5))*n["center"]
            np.testing.assert_array_equal(n["sampled_parameters"], draws)
            np.testing.assert_array_equal(n["trajectory_ids"], np.repeat(np.arange(100), 100))
            curves = n["synthetic_data"].reshape(100, 100, 3)
            np.testing.assert_array_equal(curves[:, :, 0], np.tile(n["times"], (100, 1)))
            hue_index = 4 if n["MODEL"] == "tomato" else 7
            np.testing.assert_array_equal(curves[:, :, 2], n["state_array"][:, hue_index])
            self.assertTrue((np.diff(curves[:, :, 2], axis=1) <= 1e-5).all())
            for active, precursor in ([(2, 3)] if hue_index == 4 else [(2, 3), (5, 6)]):
                np.testing.assert_allclose(n["state_array"][:, active] +
                                           n["state_array"][:, precursor], 100, atol=1e-5, rtol=0)

    def test_bad_settings_and_misaligned_solver_are_rejected(self):
        for name, replacements in [
            (GAUSSIAN, [("N_RECORDS = 10_000", "N_RECORDS = 9999")]),
            (GAUSSIAN, [("NOISE_FRACTION = 0.05", "NOISE_FRACTION = -0.1")]),
            (ODE, [("N_RECORDS = 10_000", "N_RECORDS = 9999")]),
            (ODE, [('MODEL = "tomato"', 'MODEL = "unknown"')]),
        ]:
            with self.subTest(name=name, settings=replacements), self.assertRaises(ValueError):
                run_notebook(name, replacements)
        n = self.tomato
        fake = SimpleNamespace(success=True, t=n["times"] + .01,
                               y=n["baseline_states"], message="misaligned fixture")
        with patch.dict(n, solve_ivp=lambda *args, **kwargs: fake), self.assertRaises(RuntimeError):
            n["simulate"](n["center"])


if __name__ == "__main__":
    unittest.main()
