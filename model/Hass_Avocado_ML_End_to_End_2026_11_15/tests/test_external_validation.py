import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import unittest

from _setup import TRIALS, legacy, primary
from hass_e2e import external_validation as xv
from hass_e2e.common import PATHS, PROJECT


class ExternalValidation(unittest.TestCase):
    def test_redirect_refuses_phase4_and_existing_outputs(self):
        root = TRIALS / "redirect"
        root.mkdir(parents=True, exist_ok=True)
        with xv.redirected(root):
            with self.assertRaises(PermissionError):
                xv.ext.new_output(PATHS["phase4"] / "results" / "nope")
            with self.assertRaises(ValueError):
                xv.ext.new_output(PROJECT / "results" / "outside_root")
            (root / "exists").mkdir(exist_ok=True)
            with self.assertRaises(FileExistsError):
                xv.ext.new_output(root / "exists")

    def test_open_freeze_rejects_unrelated_folders(self):
        with xv.redirected(TRIALS):
            with self.assertRaises(ValueError):
                xv.ext.open_freeze(str(PATHS["hass_ml"]))
            path, manifest = xv.ext.open_freeze(str(PATHS["phase4_frozen"]))
            self.assertEqual(len(manifest["models"]), 16)

    def test_unit_contract(self):
        q = legacy.native_to_nmol(12.3, "uL/kg/h", volume_reference_temperature_C=20, volume_reference_pressure_Pa=101325)
        self.assertAlmostEqual(q * 8.314462618 * 293.15 * 3600 / 101325, 12.3, places=12)
        for bad in ("ppm", "uL/L"):
            with self.assertRaises(ValueError):
                legacy.native_to_nmol(1.0, bad)
        with self.assertRaises(ValueError):
            legacy.native_to_nmol(1.0, "uL/kg/h")

    def test_checked_rows_reject_targets_in_features(self):
        row = {k: v for k, v in primary()[0].items()}
        with self.assertRaises(ValueError):
            legacy.checked_rows([row], "protocol", False)

    def test_external_check_reports_blocker_honestly(self):
        status = xv.external_check()
        self.assertFalse(status["independent_confirmation_available"])
        self.assertIn("No reviewed, untouched", status["blocker"])


class ExternalRoundTwo(unittest.TestCase):
    def test_copied_freeze_without_passed_stage_is_rejected(self):
        import shutil
        from hass_e2e.common import RESULTS
        source = RESULTS.parent / "results"
        runs = [p for p in source.iterdir() if (p / "models" / "frozen" / "manifest.json").exists()
                and (p / "pipeline_state.json").exists()]
        if not runs:
            self.skipTest("no frozen run")
        fake = RESULTS / "_test_fake_freeze_run" / "models" / "frozen"
        if not fake.exists():
            fake.mkdir(parents=True)
            shutil.copyfile(runs[0] / "models" / "frozen" / "manifest.json", fake / "manifest.json")
        with xv.redirected(TRIALS):
            with self.assertRaises(ValueError):
                xv.ext.open_freeze(str(fake))

    def test_receipt_ids_must_be_plain_names(self):
        from hass_e2e.common import StageError
        for bad in (r"..\x", "../x", "a/b", ".."):
            with self.assertRaises(StageError):
                xv.external_score(bad, "targets.csv")


if __name__ == "__main__":
    unittest.main()
