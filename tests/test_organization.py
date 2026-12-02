"""Check navigation, byte-preserving moves and safe notebook verification."""
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote

import nbformat

ROOT = Path(__file__).resolve().parents[1]


class OrganizationTests(unittest.TestCase):
    def test_workspace_and_run_tasks_use_the_exact_project_without_a_shell(self):
        workspace = json.loads((ROOT/"CODEX_EDITING.code-workspace").read_text())
        self.assertEqual(len(workspace["folders"]), 1)
        self.assertEqual((ROOT/workspace["folders"][0]["path"]).resolve(), ROOT)
        tasks = json.loads((ROOT/".vscode/tasks.json").read_text())["tasks"]
        self.assertEqual(len(tasks), 2)
        for task in tasks:
            self.assertEqual(task["type"], "process")
            executable = task["command"].replace("${workspaceFolder}", str(ROOT))
            self.assertEqual(Path(executable).resolve(), (ROOT/".venv/Scripts/python.exe").resolve())
            self.assertEqual(task["options"]["cwd"], "${workspaceFolder}")
            self.assertEqual(task["args"][0], "${workspaceFolder}/scripts/verify_project.py")
        self.assertEqual(sum("--full" in task["args"] for task in tasks), 1)

    def test_first_verification_run_publishes_in_progress_report_before_checks(self):
        from scripts import verify_project
        with tempfile.TemporaryDirectory(dir=ROOT/"tmp") as directory:
            target = Path(directory)/"first_run"
            def inspect_report(registry):
                payload = json.loads((target/"verification.json").read_text())
                self.assertFalse(payload["complete"])
                self.assertEqual(payload["checks"], [])
                raise RuntimeError("stop after the initialization fixture")
            arguments = ["verify_project.py", "--report-dir", str(target)]
            with patch.object(sys, "argv", arguments), patch.dict(os.environ), patch.object(verify_project, "check_sources", side_effect=inspect_report):
                with self.assertRaisesRegex(RuntimeError, "initialization fixture"):
                    verify_project.main()

    def test_all_current_notebooks_are_registered_once_and_linked(self):
        registry = json.loads((ROOT/"data/metadata/project_workflows.json").read_text())
        paths = [row["path"] for row in registry["notebooks"]]
        actual = {p.relative_to(ROOT).as_posix() for folder in ["model", "image_detection", "synthetic_data"] for p in (ROOT/folder).rglob("*.ipynb")}
        self.assertEqual(len(paths), len(set(paths)))
        self.assertEqual(set(paths), actual)
        homepage = (ROOT/"README.md").read_text(encoding="utf-8")
        for name in paths:
            self.assertIn(f"]({name})", homepage)

    def test_every_move_preserves_bytes_and_root_is_unambiguous(self):
        with (ROOT/"results/organization/20261024/moves.csv").open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertTrue(rows)
        for row in rows:
            with self.subTest(source=row["source"]):
                target = (ROOT/row["destination"]).resolve()
                self.assertTrue(target.is_relative_to(ROOT))
                self.assertTrue(target.is_file())
                self.assertFalse((ROOT/row["source"]).exists())
                with target.open("rb") as stream:
                    actual = hashlib.file_digest(stream, "sha256").hexdigest()
                self.assertEqual(actual, row["sha256_before"])
                self.assertEqual(actual, row["sha256_after"])
        self.assertFalse(list(ROOT.glob("*.ipynb")))
        self.assertFalse(list(ROOT.glob("*.csv")))
        self.assertFalse((ROOT/"generated_data").exists())
        self.assertFalse((ROOT/"synthetic_data/generated_data").exists())

    def test_current_navigation_links_resolve(self):
        for filename in ["README.md", "docs/organization.md", "archive/README.md", "data/README.md", "papers/README.md", "results/README.md"]:
            path = ROOT/filename
            for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "#")):
                    continue
                destination = (path.parent/unquote(target.split("#")[0])).resolve()
                with self.subTest(document=filename, target=target):
                    self.assertTrue(destination.exists(), str(destination))

    def test_no_save_preserves_notebook_on_success_and_error(self):
        env = os.environ.copy()
        env.update(PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        env.pop("PYTHONPATH", None)
        with tempfile.TemporaryDirectory(dir=ROOT/"tmp") as directory:
            for failing in [False, True]:
                path = Path(directory)/"preserve.ipynb"
                cell = nbformat.v4.new_code_cell("raise ValueError('expected fixture failure')" if failing else "print('fresh kernel passed')")
                document = nbformat.v4.new_notebook(cells=[cell])
                nbformat.write(document, path)
                before = path.read_bytes()
                result = subprocess.run([sys.executable, str(ROOT/"scripts/run_notebooks.py"), "--no-save", str(path)], cwd=ROOT,
                                        env=env, capture_output=True, text=True, timeout=60)
                with self.subTest(failing=failing):
                    self.assertEqual(result.returncode == 0, not failing, result.stderr)
                    self.assertEqual(path.read_bytes(), before)
                    self.assertIn("expected fixture failure" if failing else "fresh kernel passed", result.stdout+result.stderr)

    def test_runner_rejects_external_working_directory(self):
        result = subprocess.run([sys.executable, str(ROOT/"scripts/run_notebooks.py"), "--working-directory", str(ROOT.parent),
                                 "--no-save", "synthetic_data/AugGuide_GaussianNoise_SyntheticData.ipynb"],
                                cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Working directory must be an existing folder inside this project", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
