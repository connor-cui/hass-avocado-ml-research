"""Relocation regressions: read existing research artifacts, never regenerate them."""
import ast
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path
import pickle
import subprocess
import sys
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import cv2
import nbformat
import numpy as np
import pandas as pd
from model import ethylene_model_core as core
from synthetic_data import gwanpua2018_ode_parameter_sampling as sampling


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def notebook_source(path):
    document = json.loads(path.read_text(encoding="utf-8"))
    return "\n".join(textwrap.dedent("".join(c["source"]))
                     for c in document["cells"] if c["cell_type"] == "code")


class RelocationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = json.loads((ROOT / "results/model/restructure_audit.json").read_text(encoding="utf-8"))
        cls.moves = cls.audit["relocation_map"]
        cls.model_path = ROOT / "model/baseline/Synthetic_Data_Tomato.ipynb"
        cls.model_document = json.loads(cls.model_path.read_text(encoding="utf-8"))
        cls.definitions = "\n".join("".join(c["source"]) for c in cls.model_document["cells"]
                                   if c["cell_type"] == "code" and "model-definition" in c.get("metadata", {}).get("tags", []))

    def test_tagged_model_definitions_identical(self):
        self.assertEqual(hashlib.sha256(self.definitions.encode()).hexdigest(), sampling.TOMATO_DEFINITION_HASH)
        self.assertEqual(core.CANONICAL_DEFINITION_SHA256, sampling.TOMATO_DEFINITION_HASH)

    def test_functions_outside_documented_task3_repairs_unchanged(self):
        # Normalize only approved source locations in the adapter's literal paths.
        inverse = {new: old for old, new in self.moves.items()}
        class RestoreLocations(ast.NodeTransformer):
            def visit_Constant(self, node):
                if isinstance(node.value, str) and node.value in inverse:
                    return ast.copy_location(ast.Constant(inverse[node.value]), node)
                return node
            def visit_Name(self, node):
                if node.id == "SOURCE_DIR":
                    return ast.copy_location(ast.Name(id="ROOT", ctx=node.ctx), node)
                return node

        # These Task 3 repairs are tested independently against equations,
        # controlled image fixtures and malformed inputs. Preserve every other
        # pre-repair function exactly; do not rewrite the historical audit.
        corrected = {
            "Synthetic_Data_Tomato.ipynb": {"simulate", "_aligned_observations", "residuals", "fit_data", "error_metrics"},
            "Chat_Tomato_Validation.ipynb": {"fit_training", "evaluate_fold"},
            "ethylene_model_core.py": {"simulate"},
            "Image_Detection_Final.ipynb": {"circular_hue_mean", "measure_hue"},
            # Final refinement adds real-input guards; the reviewed AST ledger and
            # independent mathematical tests cover these targeted changes.
            "gwanpua2018_ode_parameter_sampling.py": {"_reference_definitions", "__init__", "generate", "_finite_positive", "validate_times", "_check_shape", "simulate", "reference_initial_conditions"},
            "synthetic_data_io.py": {"inside_project", "read_table", "convert_emission", "uncertainty_sd", "validate_data"},
        }
        for old in ["Synthetic_Data_Tomato.ipynb", "Chat_Tomato_Validation.ipynb", "Image_Detection_Final.ipynb",
                    "ethylene_model_core.py", "gwanpua2018_ode_parameter_sampling.py",
                    "synthetic_data_io.py"]:
            path = ROOT / self.moves[old]
            source = notebook_source(path) if path.suffix == ".ipynb" else path.read_text(encoding="utf-8")
            tree = RestoreLocations().visit(ast.parse(source))
            functions = {n.name: ast.dump(n, include_attributes=False) for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
            with self.subTest(file=old):
                excluded = corrected.get(old, set())
                self.assertEqual({k:v for k,v in functions.items() if k not in excluded},
                                 {k:v for k,v in self.audit["function_ast"][old].items() if k not in excluded})

    def test_reviewed_model_source_fingerprints(self):
        # Updated source registry pins reviewed science instead of notebook PNGs.
        self.assertEqual(digest(ROOT / 'model/ethylene_model_core.py'), sampling.TOMATO_HASH)
        sampling._reference_definitions()

    def test_configured_parameters_and_thresholds_unchanged(self):
        for old in ["Synthetic_Data_Tomato.ipynb", "Chat_Tomato_Validation.ipynb", "Image_Detection_Final.ipynb",
                    "gwanpua2018_ode_parameter_sampling.py", "synthetic_data_io.py"]:
            before = self.audit["source_snapshots"][old]
            if isinstance(before, list):
                before = "\n".join("".join(s) for s in before)
            path = ROOT / self.moves[old]
            after = notebook_source(path) if path.suffix == ".ipynb" else path.read_text(encoding="utf-8")
            # Remove only the added path bootstrap, including its sys.path index 0.
            lines = after.splitlines()
            starts = [i for i, line in enumerate(lines) if line.startswith("# Resolve project paths when launched")]
            for start in reversed(starts):
                end = next(i for i in range(start, len(lines)) if lines[i].strip() == "sys.path.insert(0, str(PROJECT_ROOT))")
                del lines[start:end+1]
            after = "\n".join(lines)
            def constants(source):
                tree = ast.parse(source)
                # Runtime/function repairs have independent Task 3 regressions;
                # here retain the original configured parameters and thresholds.
                class ModuleConfiguration(ast.NodeTransformer):
                    def visit_FunctionDef(self, node): return None
                tree = ModuleConfiguration().visit(tree)
                return Counter(repr(n.value) for n in ast.walk(tree)
                               if isinstance(n, ast.Constant) and isinstance(n.value, (int, float, complex))
                               and not isinstance(n.value, bool))
            with self.subTest(file=old):
                self.assertEqual(constants(before), constants(after))

    def test_saved_model_predictions_and_measured_rows_unchanged(self):
        model = {"__name__": "relocation_regression"}
        exec(compile(self.definitions, "protected model definitions", "exec"), model)
        saved = pd.read_csv(ROOT / "data/synthetic/cherry_tomato_synthetic.csv").query("scenario_id == 0")
        states, emission = model["simulate"](core.FITTED_PARAMETERS, saved.day.to_numpy())
        np.testing.assert_allclose(emission, saved.ethylene_ul_kg_h, rtol=1e-7, atol=1e-7)
        np.testing.assert_allclose(states[4], saved.hue, rtol=1e-7, atol=1e-7)
        daily = pd.read_csv(ROOT / "data/synthetic/review/cherry_tomato_daily_synthetic.csv")
        measured = daily.loc[daily.source.eq("MEASURED")]
        np.testing.assert_array_equal(measured.day, core.t_obs)
        np.testing.assert_array_equal(measured.ethylene_ul_kg_h, core.ethylene_obs)
        np.testing.assert_array_equal(measured.hue_degrees, core.hue_obs)

    def test_detector_matches_pre_move_outputs_on_original_images(self):
        tree = ast.parse(notebook_source(ROOT / "image_detection/Image_Detection_Final.ipynb"))
        functions = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
        scope = {"np": np, "cv2": cv2}
        exec(compile(ast.Module(body=functions, type_ignores=[]), "unchanged detector functions", "exec"), scope)
        settings = json.loads((ROOT / "results/image_detection/detector_parameters.json").read_text())
        for day, info in self.audit["external_images"].items():
            path = Path(info["path"])
            self.assertEqual(digest(path), info["sha256"])
            image = cv2.imread(str(path)); self.assertIsNotNone(image)
            actual = scope["measure_hue"](image, **settings["parameters"])
            expected = self.audit["image_baseline"][day]
            for field in ["hue", "hue_opencv", "saturation", "value"]:
                self.assertAlmostEqual(actual[field], expected[field], places=12)
            self.assertEqual(actual["valid_pixels"], expected["valid_pixels"])
            self.assertEqual(list(actual["roi"]), expected["roi"])

    def test_all_image_manifest_paths_resolve(self):
        data = pd.read_csv(ROOT / "results/image_detection/image_manifest.csv")
        self.assertEqual(len(data), 300)
        self.assertEqual(set(data.source_day), {0, 5, 9})
        for row in data.itertuples():
            path = Path(row.path)
            self.assertTrue(path.is_relative_to(ROOT / "data/images/augmented"))
            self.assertTrue(path.is_file())
            self.assertTrue(Path(row.source_image).is_file())

    def test_retained_image_checks_and_edge_cases(self):
        # Preserve useful checks from the superseded temporary image verifier,
        # reading saved copies rather than regenerating augmented photographs.
        tree = ast.parse(notebook_source(ROOT / "image_detection/Image_Detection_Final.ipynb"))
        scope = {"np": np, "cv2": cv2}
        exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef)], type_ignores=[]),
                     "protected image functions", "exec"), scope)
        manifest = pd.read_csv(ROOT / "results/image_detection/image_manifest.csv")
        settings = json.loads((ROOT / "results/image_detection/detector_parameters.json").read_text())
        self.assertFalse(set(manifest.source_day) & set(settings["held_out_days"]))
        self.assertTrue(manifest.split.eq("training").all())
        self.assertTrue(manifest.hue_unit.eq("degrees").all())
        self.assertTrue(np.isfinite(manifest.extracted_hue).all())
        for index in [0, 99, 100, 199, 200, 299]:
            row = manifest.iloc[index]
            saved = cv2.imread(row.path)
            result = scope["measure_hue"](saved, **settings["parameters"])
            self.assertAlmostEqual(result["hue"], row.extracted_hue, places=8)
            self.assertAlmostEqual(result["hue"], 2 * result["hue_opencv"], places=10)
        uniform = np.full((100, 100, 3), [20, 80, 140], dtype=np.uint8)
        self.assertTrue(np.isfinite(scope["measure_hue"](uniform)["hue"]))
        with self.assertRaises(ValueError):
            scope["measure_hue"](np.zeros((100, 100, 3), dtype=np.uint8))

    def test_retained_evaluation_accounting_and_metric_checks(self):
        # These read-only assertions replace tmp/tomato_audit/check_evaluation_outputs.py.
        results = pd.read_csv(ROOT / "results/model/validation/model_evaluation_results.csv")
        for section, count in [("anchored", 4), ("forward", 2), ("synthetic_recovery", 60)]:
            subset = results.loc[results.section.eq(section)]
            self.assertEqual(len(subset), count)
            self.assertTrue(subset.status.isin(["ok", "failed"]).all())
            if section == "synthetic_recovery":
                self.assertTrue(subset.groupby("noise_level").size().eq(20).all())
                continue
            for row in subset.itertuples():
                times = [float(v) for v in row.training_days.split(",")]
                self.assertIn(0, times)
                self.assertNotIn(row.day, times)
                if section == "forward":
                    self.assertLess(max(times), row.day)
                self.assertTrue(np.isclose(row.ethylene_residual, row.observed_ethylene-row.predicted_ethylene, equal_nan=True))
        for row in results.loc[results.section.eq("comparison")].itertuples():
            subset = results.loc[results.section.eq(row.evaluation)]
            field = "predicted_ethylene" if row.method == "mechanistic" else "baseline_ethylene"
            errors = subset.observed_ethylene-subset[field]
            self.assertTrue(np.isclose(row.RMSE, np.sqrt(np.mean(errors**2)), equal_nan=True))
            self.assertTrue(np.isclose(row.MAE, np.mean(abs(errors)), equal_nan=True))
        self.assertEqual(len(list((ROOT / "results/model/validation").glob("evaluation_*.png"))), 4)

    def test_retained_method_notebooks_are_self_contained(self):
        allowed = {"numpy", "scipy", "matplotlib", "pathlib", "datetime", "csv"}
        for path in (ROOT / "synthetic_data").glob("*.ipynb"):
            document = nbformat.read(path, as_version=4)
            nbformat.validate(document)
            source = "\n".join(c.source for c in document.cells if c.cell_type == "code")
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    self.assertTrue(all(n.name.split(".")[0] in allowed for n in node.names))
                elif isinstance(node, ast.ImportFrom):
                    self.assertIn(node.module.split(".")[0], allowed)
            self.assertIn("synthetic_data", source)
            self.assertNotIn("np.save", source)
            self.assertNotIn("savetxt", source)

    def test_artifacts_outside_authorized_task3_refresh_preserved(self):
        # Task 3 executes the detector and a fresh validation study. The latter
        # adds failure-reason fields; neither output is a measured input.
        # Numerical parity/metric recalculation are independently checked.
        refreshed = {'results/image_detection/augmentation_drift_summary.csv',
                     'results/image_detection/original_image_results.csv',
                     'results/image_detection/tuning_scores.csv',
                     'results/image_detection/augmentation_examples.png',
                     'results/model/validation/model_evaluation_results.csv'}
        with (ROOT / "results/model/restructure_moves.csv").open(encoding="utf-8", newline="") as f:
            moves = list(csv.DictReader(f))
        for row in moves:
            target = ROOT / row["destination"]
            if (target.suffix.lower() in {".csv", ".png"} and target.name != "image_manifest.csv"
                    and row['destination'] not in refreshed):
                with self.subTest(path=row["destination"]):
                    self.assertEqual(digest(target), row["sha256_before"])

    def test_checkpoint_identity_and_scientific_cache_payload(self):
        info = self.audit["checkpoint_migration"]
        self.assertTrue(info["migrated"])
        metadata = json.loads((ROOT / "results/model/current/run_metadata.json").read_text())
        path = ROOT / "model/validation/Chat_Tomato_Validation.ipynb"
        # Match the existing evaluator's exact source serialization.
        doc = json.loads(path.read_text(encoding="utf-8"))
        source = "\n".join("".join(c["source"]) for c in doc["cells"] if c["cell_type"] == "code")
        key = hashlib.sha256((self.definitions + source + json.dumps(metadata, sort_keys=True)).encode()).hexdigest()
        with (ROOT / "results/model/validation/tomato_evaluation_checkpoint.pkl").open("rb") as f:
            cache = pickle.load(f)
        self.assertEqual(cache["key"], key)
        # Preserve the historical relocation evidence separately. Task 3 changed
        # failure handling and source identity, so current results must come from
        # a fresh evaluation rather than relabeling the earlier checkpoint.
        with (ROOT / "results/model/code_audit/pre_task3_evaluation_checkpoint.pkl").open("rb") as f:
            historical = pickle.load(f)
        for name, expected in info["unchanged_scientific_payload_sha256"].items():
            self.assertEqual(hashlib.sha256(pickle.dumps(historical[name])).hexdigest(), expected)
        self.assertEqual(len(cache["fits"]), 5)
        self.assertEqual(len(cache["recovery"]), 60)

    def test_reference_copies_identical_to_external_originals(self):
        for item in self.audit["reference_copies"]:
            self.assertEqual(digest(ROOT / item["project_copy"]), item["sha256"])
            self.assertEqual(digest(Path(item["external_original"])), item["sha256"])

    def test_notebook_syntax_and_preserved_saved_outputs(self):
        for folder in ["model/baseline", "model/validation", "image_detection", "synthetic_data"]:
            for path in (ROOT / folder).glob("*.ipynb"):
                with self.subTest(path=path):
                    nbformat.validate(nbformat.read(path, as_version=4))
                    ast.parse(notebook_source(path))

    def test_package_imports_from_notebook_subdirectory(self):
        env = os.environ.copy(); env["PYTHONDONTWRITEBYTECODE"] = "1"
        env.pop("PYTHONPATH", None)
        for folder in ["model/baseline", "model/validation", "image_detection", "synthetic_data"]:
            for path in (ROOT / folder).glob("*.ipynb"):
                if path.name == "Model_Final.ipynb":
                    continue  # Immutable legacy reference has no new bootstrap.
                source = notebook_source(path)
                if folder == "synthetic_data":
                    # These notebooks now embed their inputs and never resolve project imports.
                    self.assertNotIn("sys.path", source)
                    continue
                if path.name in {"Image_Detection_Traditional_Improved.ipynb", "Image_Detection_AI_Improved.ipynb"}:
                    # These detectors intentionally import third-party packages
                    # only. Execute their definitions from the notebook folder;
                    # they do not need a project-package bootstrap.
                    document = nbformat.read(path, as_version=4)
                    code = next(c.source for c in document.cells if c.cell_type == "code")
                    code += "\nassert callable(measure_hue) and callable(analyze_image)\n"
                    with self.subTest(notebook=path.name):
                        result = subprocess.run([sys.executable, "-c", code], cwd=path.parent, env=env,
                                                text=True, capture_output=True, timeout=60)
                        self.assertEqual(result.returncode, 0, result.stderr)
                    continue
                lines = source.splitlines()
                start = next(i for i, line in enumerate(lines) if line.startswith("# Resolve project paths when launched"))
                end = next(i for i in range(start, len(lines)) if lines[i].strip() == "sys.path.insert(0, str(PROJECT_ROOT))")
                code = "\n".join(lines[start:end+1])
                code += f"\nassert PROJECT_ROOT == __import__('pathlib').Path({str(ROOT)!r})\n"
                code += "from model import ethylene_model_core\nfrom synthetic_data import gwanpua2018_ode_parameter_sampling"
                with self.subTest(notebook=path.name):
                    result = subprocess.run([sys.executable, "-c", code], cwd=path.parent, env=env,
                                            text=True, capture_output=True, timeout=60)
                    self.assertEqual(result.returncode, 0, result.stderr)

    def test_notebook_runner_rejects_external_write_target(self):
        env = os.environ.copy(); env["PYTHONDONTWRITEBYTECODE"] = "1"
        env.pop("PYTHONPATH", None)
        result = subprocess.run([sys.executable, "scripts/run_notebooks.py", str(ROOT.parent / "outside.ipynb")],
                                cwd=ROOT, env=env, text=True, capture_output=True, timeout=60)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Notebook execution/save path must be an .ipynb inside this project", result.stderr)

    def test_environments_retained_at_original_paths(self):
        with (ROOT / "results/model/restructure_inventory.csv").open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row["original"].startswith((".venv/", "tmp/tomato_runtime/")):
                    path = ROOT / row["original"]
                    self.assertTrue(path.is_file(), row["original"])
                    self.assertEqual(path.stat().st_size, int(row["bytes"]), row["original"])
                    if row["sha256"]:
                        self.assertEqual(digest(path), row["sha256"], row["original"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
