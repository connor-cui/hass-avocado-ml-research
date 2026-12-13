"""The Micro-Tom loader refuses sealed test/secondary series unless the scoring lock exists (brief Phase 4)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from model.micro_tom import data_mt as D  # noqa: E402


class LoaderGuard(unittest.TestCase):
    def test_lock_absent(self):
        self.assertFalse(D.LOCK.exists(), "the scoring lock must not exist before Phase 8")

    def test_sealed_ids_parsed(self):
        ids = D.sealed_ids()
        for sid in ["C017", "C022", "C132a", "C153", "C300", "C301a", "C301b", "C132b"]:
            self.assertIn(sid, ids)
        for sid in ["C020", "C064a", "C106a", "C111", "C018a", "C117", "C138", "C114", "C035"]:
            self.assertNotIn(sid, ids)

    def test_refuses_each_sealed_id(self):
        for sid in sorted(D.SEALED_IDS_FROZEN):
            with self.assertRaises(D.ScoringLockError):
                D.load_series([sid])
            with self.assertRaises(D.ScoringLockError):
                D.guard(["C020", sid])

    def test_development_ids_pass_guard(self):
        D.guard(["C020", "C064a", "C064b", "C106a", "C111"])


if __name__ == "__main__":
    unittest.main()
