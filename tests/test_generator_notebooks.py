"""Refinement regressions: scale, immutable exports and protected project files."""
from pathlib import Path
import hashlib
import json
import os
import tempfile
import unittest
from unittest.mock import patch
import nbformat
import numpy as np
import pandas as pd
from synthetic_data import notebook_workflow as workflow
try:
    from synthetic_data import gaussian_observation_noise as gaussian
except ImportError:
    gaussian = None  # Standalone API retired; current generator is the self-contained notebook.
from synthetic_data.synthetic_data_io import COLUMNS, EMISSION

ROOT = Path(__file__).resolve().parents[1]


class GeneratorNotebookTests(unittest.TestCase):
    def test_configurable_complete_counts(self):
        for value in ["5000", "10000", "20000"]:
            with patch.dict(os.environ, SYNTHETIC_ROWS=value):
                self.assertEqual(workflow.requested_rows(5), int(value))
                self.assertEqual(workflow.requested_rows(50), int(value))
        for value in ["0", "-5", "51", "5.5", "not-a-count"]:
            with patch.dict(os.environ, SYNTHETIC_ROWS=value), self.assertRaises(ValueError):
                workflow.requested_rows(50)

    @unittest.skipIf(gaussian is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_noise_ten_thousand_rows_and_distribution(self):
        data, metadata = workflow.tomato_inputs()
        result = gaussian.generate(data, gaussian.NoiseConfig(replicates=2000, seed=2026,
            assumed_relative_sigma=.02, zero_policy="preserve", negative_policy="clip",
            purpose="robustness"), metadata=metadata)
        self.assertEqual(len(result.data), 10000)
        nonzero = result.records.sigma.gt(0)
        standardized = ((result.records.raw_draw-result.records.original_emission)[nonzero]
                        / result.records.loc[nonzero, "sigma"])
        # 8000 seeded draws: broad statistical bounds catch scale/centering defects.
        self.assertLess(abs(standardized.mean()), .05)
        self.assertLess(abs(standardized.std()-1), .05)
        self.assertTrue(result.data[EMISSION].ge(0).all())
        self.assertEqual(result.records.source_record_id.nunique(), 5)
        self.assertEqual(result.records.leakage_group.nunique(), 1)

    def test_both_ode_modes_support_ten_thousand_rows(self):
        from test_synthetic_data import tomato_config, avocado_config, context
        from synthetic_data.gwanpua2018_ode_parameter_sampling import generate
        for factory in [tomato_config, avocado_config]:
            result = generate(np.linspace(0, 8, 50), factory(trajectories=200), context=context())
            self.assertEqual(len(result.data), 10000)
            self.assertEqual(result.records.trajectory_id.nunique(), 200)
            self.assertTrue(result.data[EMISSION].ge(0).all())

    def test_repeat_export_never_overwrites_a_conflict(self):
        from test_synthetic_data import tomato_config, context
        from synthetic_data.gwanpua2018_ode_parameter_sampling import generate
        result = generate([0., 3.], tomato_config(trajectories=1), context=context())
        with tempfile.TemporaryDirectory(dir=ROOT/"tmp") as directory:
            # Redirect only this workflow's output root to a project-local fixture.
            with patch.object(workflow, "ROOT", Path(directory)):
                paths = workflow.export_or_verify(result, "fixture")
                original = [p.read_bytes() for p in paths]
                self.assertEqual(workflow.export_or_verify(result, "fixture"), paths)
                result.data.loc[0, EMISSION] += .001
                with self.assertRaises(FileExistsError):
                    workflow.export_or_verify(result, "fixture")
                self.assertEqual([p.read_bytes() for p in paths], original)
                paths[1].unlink()
                with self.assertRaises(FileExistsError):
                    workflow.export_or_verify(result, "fixture")

    def test_protected_files_byte_identical_to_before(self):
        ledger = json.loads((ROOT/"results/synthetic_data/refinement/before.json").read_text())
        # The later scientific audit permits only the documented simulator guards
        # and their required provenance/output refresh. Keep the original ledger.
        review = json.loads((ROOT/"results/model/project_audit_20261021/model_input_review.json").read_text())
        for name, expected in ledger["protected"].items():
            if name in review["current_hashes"]:
                self.assertEqual(expected, review["before_hashes"][name])
                expected = review["current_hashes"][name]
            # Follow the explicitly approved Markdown-only edit without changing
            # historical evidence or allowing changes to detector code.
            edits = json.loads((ROOT/"data/metadata/approved_source_edits.json").read_text())["edits"]
            for edit in edits:
                if edit["file"] == name:
                    self.assertEqual(expected, edit["before_sha256"])
                    document = nbformat.read(ROOT/name, as_version=4)
                    source = "\n".join(c.source for c in document.cells if c.cell_type == "code")
                    self.assertEqual(hashlib.sha256(source.encode()).hexdigest(), edit["code_sha256"])
                    expected = edit["after_sha256"]
            with self.subTest(file=name), (ROOT/name).open("rb") as handle:
                self.assertEqual(hashlib.file_digest(handle,"sha256").hexdigest(),expected)

    def test_full_scale_exports_and_per_trajectory_provenance(self):
        for name in ["gaussian_relative2pct_5000_seed2026", "ode_tomato_5000_seed2026", "ode_avocado_5000_seed2026"]:
            with self.subTest(export=name):
                data = pd.read_csv(ROOT/"data/synthetic"/(name+".csv"))
                manifest = json.loads((ROOT/"data/synthetic"/(name+".manifest.json")).read_text(encoding="utf8"))
                self.assertEqual(list(data),COLUMNS)
                self.assertEqual(len(data),5000)
                self.assertTrue(np.isfinite(data[EMISSION]).all())
                self.assertTrue(data[EMISSION].ge(0).all())
                records = pd.DataFrame(manifest["records"])
                np.testing.assert_array_equal(np.sort(records.output_row),np.arange(5000))
                self.assertTrue(records.record_id.is_unique)
                self.assertTrue(records.seed.eq(2026).all())
                self.assertTrue(records.partition.eq("unassigned").all())
                self.assertEqual(len(manifest["settings"]["notebook_source_sha256"]),64)
                if name.startswith("ode"):
                    trajectories = manifest["settings"]["trajectories"]
                    self.assertEqual(len(trajectories),100)
                    for index, trajectory in enumerate(trajectories):
                        self.assertEqual(trajectory["seed"],2026)
                        self.assertEqual(trajectory["proposal_index"],index)
                        self.assertEqual(trajectory["validity"],"accepted")
                        self.assertEqual(len(trajectory["times"]),50)
                        states = np.array(trajectory["states"])
                        np.testing.assert_allclose(states[2]+states[3],100,atol=1e-5)
                        if "avocado" in name:
                            self.assertEqual(states.shape,(8,50))
                            np.testing.assert_allclose(states[5]+states[6],100,atol=1e-5)

    def test_current_notebooks_store_data_without_duplicate_scripts_or_exports(self):
        import ast
        for filename, count in [("synthetic_data/AugGuide_GaussianNoise_SyntheticData.ipynb", 2), ("synthetic_data/Gwanpua2018_HassEthylene_MonteCarlo.ipynb", 1)]:
            path = ROOT / filename
            notebook = nbformat.read(path, as_version=4)
            nbformat.validate(notebook)
            cells = [c for c in notebook.cells if c.cell_type == "code"]
            self.assertEqual(len(cells), count)
            source = "\n".join(c.source for c in cells)
            ast.parse(source)
            self.assertFalse(path.with_suffix(".py").exists())
            self.assertIn("N_RECORDS = 10_000", source)
            self.assertIn("synthetic_data", source)
            self.assertNotIn("synthetic_array", source)
            for forbidden in ["input(", "print(synthetic_data)", "np.save", "savetxt", "read_csv", "OUTPUT_DIR"]:
                self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
