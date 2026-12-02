import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import json
import unittest

from _setup import TRIALS, legacy, primary
from hass_e2e.common import StageError, write_json, write_rows
from hass_e2e.input_gate import check_features, check_targets, norm

FREEZE = dict(training_ids=["ECLN-1"], training_harvests=["2017-01-09 NZ shared harvest"])


def _row(**kw):
    base = dict(observation_id="NEW-1", study_id="S", harvest_id="2030 new harvest", group_id="B1", cultivar="Hass",
                source_url="https://example.org", barrel="B1", storage_day=3.0, temperature_C=20.0,
                assay_temperature_C=20.0, inlet_numeric_uL_L=1.0, time_origin="Days in storage")
    base.update(kw)
    return base


class InputGate(unittest.TestCase):
    """Regression tests for faults found by the 2026-11-16 harsh-condition stress test."""

    def _check(self, payload, review=None):
        folder = TRIALS / "gate"
        folder.mkdir(parents=True, exist_ok=True)
        f, r = folder / "f.json", folder / "r.json"
        f.write_text(json.dumps(payload), encoding="utf-8")
        write_json(r, review if review is not None else dict(role="exploratory_external", task="protocol"))
        return check_features(f, r, FREEZE)

    def test_valid_row_passes(self):
        self.assertEqual(self._check([_row()])["rows"], 1)

    def test_absurd_and_wrongly_typed_values_are_rejected(self):
        for bad in (dict(inlet_numeric_uL_L=1e6), dict(inlet_numeric_uL_L=-1.0), dict(storage_day=True),
                    dict(storage_day="3"), dict(temperature_C=[20]), dict(observation_id=["x"]), dict(cultivar=5),
                    dict(temperature_schedule=20), dict(inlet_numeric_uL_L=float("nan"))):
            with self.subTest(bad=bad), self.assertRaises(StageError):
                self._check([_row(**bad)])

    def test_replay_history_bounds(self):
        review = dict(role="exploratory_external", task="replay")
        with self.assertRaises(StageError):
            self._check([_row(chamber_days=[0, 3], chamber_ethylene_uL_L=[1.0, 1e300])], review)
        with self.assertRaises(StageError):
            self._check([_row(chamber_days={"a": 1}, chamber_ethylene_uL_L=[1.0])], review)
        with self.assertRaises(StageError):
            self._check([_row()], review)  # replay without a history

    def test_payload_shapes(self):
        for bad in (5, "x", [], {"rows": [_row()], "prefix": {}}, {"rows": [_row()], "extra": 1},
                    {"rows": [_row()], "prefix": [_row(emission_nmol_kg_s=None)]}):
            with self.subTest(bad=bad), self.assertRaises(StageError):
                self._check(bad)
        with self.assertRaises(StageError):
            self._check([_row()], review=["not", "a", "dict"])

    def test_harvest_variants_cannot_bypass_overlap(self):
        for harvest in (" 2017-01-09 NZ shared harvest", "2017-01-09 nz SHARED  harvest"):
            with self.subTest(harvest=harvest), self.assertRaises(StageError):
                self._check([_row(harvest_id=harvest)])
        with self.assertRaises(StageError):
            self._check([_row(observation_id=" ecln-1 ")])
        self.assertEqual(norm("  AμB  c "), norm("aµb c"))

    def test_timestamps_need_time_zones(self):
        review = dict(role="exploratory_external", task="protocol", first_target_access_utc="2030-01-01T00:00:00")
        with self.assertRaises(StageError):
            self._check([_row()], review)
        with self.assertRaises(StageError):
            self._check([_row()], dict(review, first_target_access_utc=12345))

    def test_target_units_and_values(self):
        folder = TRIALS / "gate"
        folder.mkdir(parents=True, exist_ok=True)
        good = dict(observation_id="a", target=0.5, unit="nmol/kg/s")
        for bad in (dict(good, unit="NMOL/kg/s"), dict(good, unit="μL/kg/h"), dict(good, target=1e200),
                    dict(good, target="nan"), dict(good, target="1,5")):
            path = write_rows(folder / "t.csv", [bad])
            with self.subTest(bad=bad), self.assertRaises(StageError):
                check_targets(path)
        self.assertEqual(check_targets(write_rows(folder / "ok.csv", [good])), 1)


if __name__ == "__main__":
    unittest.main()
