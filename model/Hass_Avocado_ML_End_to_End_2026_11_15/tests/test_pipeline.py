import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import subprocess
import sys
import unittest

from _setup import PROJECT, TRIALS
from hass_e2e import pipeline
from hass_e2e.common import StageError, read_json


class Pipeline(unittest.TestCase):
    def test_stage_gate_refuses_missing_prerequisites(self):
        folder = TRIALS / "gate_run"
        folder.mkdir(parents=True, exist_ok=True)
        run = pipeline.Run(folder, "smoke", "test")
        run.state["stages"] = {}
        with self.assertRaises(StageError):
            run.execute("train", lambda r: {"should": "not run"})
        self.assertNotIn("train", run.state["stages"])

    def test_failed_stage_marks_downstream_stale_and_keeps_files(self):
        folder = TRIALS / "failing_run"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "kept.txt").write_text("previous output", encoding="utf-8")
        run = pipeline.Run(folder, "smoke", "test")
        run.state["stages"] = {"preflight": {"status": "passed", "code": run.code},
                               "splits": {"status": "passed", "code": run.code}}

        def boom(_):
            raise StageError("deliberate")
        with self.assertRaises(StageError):
            run.execute("data", boom)
        state = read_json(folder / "pipeline_state.json")
        self.assertEqual(state["stages"]["data"]["status"], "failed")
        self.assertEqual(state["stages"]["splits"]["status"], "stale")
        self.assertTrue((folder / "kept.txt").exists())

    def test_every_stage_has_a_function_and_known_prerequisites(self):
        self.assertEqual(set(pipeline.FUNCTIONS), set(pipeline.STAGES))
        for stage, needs in pipeline.REQUIRES.items():
            for need in needs:
                self.assertLess(pipeline.STAGES.index(need), pipeline.STAGES.index(stage))

    def test_cli_status_runs(self):
        result = subprocess.run([sys.executable, "-B", str(PROJECT / "run_pipeline.py"), "status"], capture_output=True,
                                text=True, cwd=PROJECT, timeout=300)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("runs", result.stdout)

    def test_latest_complete_full_run_reproduces_phase4(self):
        latest = PROJECT / "results" / "LATEST_RUN.json"
        if not latest.exists():
            self.skipTest("no complete full run yet")
        run = PROJECT / "results" / read_json(latest)["run_id"]
        state = read_json(run / "pipeline_state.json")
        self.assertTrue(state["all_stages_passed"])
        self.assertTrue(state["single_code_version"])
        recon = read_json(run / "audits" / "phase4_reconciliation.json")
        self.assertTrue(recon["passed"])
        self.assertEqual(recon["metric_rows_compared"], 438)
        self.assertEqual(recon["max_abs_prediction_difference"], 0.0)

    def test_every_module_imports_in_a_fresh_process(self):
        """Regression: joblib/threadpoolctl live in .deps and must not be imported before the adapter."""
        for module in ("verify_run", "train_models", "freeze_models", "sensitivity", "external_validation",
                       "make_figures", "make_report", "pipeline", "evaluate_models"):
            result = subprocess.run([sys.executable, "-B", "-c", f"import hass_e2e.{module}"], cwd=PROJECT / "src",
                                    capture_output=True, text=True, timeout=300)
            self.assertEqual(result.returncode, 0, f"{module}: {result.stderr[-500:]}")

    def test_resume_redoes_a_stage_whose_outputs_were_removed(self):
        folder = TRIALS / "resume_outputs"
        (folder / "splits").mkdir(parents=True, exist_ok=True)
        run = pipeline.Run(folder, "smoke", "test")
        output = folder / "splits" / "outer_splits.json"
        output.write_text("[]", encoding="utf-8")
        run.state["stages"] = {"splits": {"status": "passed", "code": run.code, "summary": {},
                                          "outputs": {"splits/outer_splits.json": pipeline.sha256(output)}}}
        calls = []
        run.state["stages"]["preflight"] = {"status": "passed", "code": run.code}
        run.state["stages"]["data"] = {"status": "passed", "code": run.code}
        run.execute("splits", lambda r: calls.append("ran") or {}, resume=True)
        self.assertEqual(calls, [], "intact outputs should be reused")
        output.write_text("[1]", encoding="utf-8")  # modified output -> must be redone
        run.execute("splits", lambda r: calls.append("ran") or {}, resume=True)
        self.assertEqual(calls, ["ran"])

    def test_verify_runs_in_fresh_process_without_modifying_saved_runs(self):
        """Read-only: verify() of the latest complete smoke run in a fresh process; no stage state is written."""
        runs = sorted(p for p in (PROJECT / "results").glob("*_smoke")
                      if (p / "pipeline_state.json").exists() and read_json(p / "pipeline_state.json").get("all_stages_passed"))
        if not runs:
            self.skipTest("no complete smoke run")
        state = runs[-1] / "pipeline_state.json"
        before = state.read_bytes()
        code = ("import sys; sys.dont_write_bytecode=True; from hass_e2e import model_adapters as m; "
                "from hass_e2e.verify_run import verify; from hass_e2e.common import load_config; "
                "r=verify(__import__('pathlib').Path(sys.argv[1]), m.load_data()[0], "
                "load_config('experiment_protocol')['profiles']['smoke']); assert r['passed']")
        result = subprocess.run([sys.executable, "-B", "-c", code, str(runs[-1])], capture_output=True, text=True,
                                cwd=PROJECT / "src", timeout=900)
        self.assertEqual(result.returncode, 0, result.stderr[-800:])
        self.assertEqual(state.read_bytes(), before)

    def test_second_process_cannot_take_a_live_run_lock(self):
        import os
        folder = TRIALS / "locked_run"
        folder.mkdir(parents=True, exist_ok=True)
        with pipeline.RunLock(folder):
            with self.assertRaises(StageError):
                pipeline.RunLock(folder).__enter__()
        (folder / "pipeline.lock").write_text('{"pid": 999999}', encoding="utf-8")  # stale lock of a dead process
        with pipeline.RunLock(folder):
            self.assertTrue((folder / "pipeline.lock").exists())
        self.assertTrue(any(p.name.startswith("pipeline.lock.stale") for p in folder.iterdir()))
        self.assertTrue(os.getpid())


if __name__ == "__main__":
    unittest.main()
