import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (adds src/ and the .deps path before third-party imports)
import copy
import unittest
from unittest.mock import patch

from _setup import legacy, primary
from hass_e2e import data_compatibility as dc
from hass_e2e.common import StageError


class DataCompatibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.histories = legacy.verified_histories()
        cls.registry = dc.build_registry(primary(), cls.histories)

    def test_counts_match_phase4_and_only_class_a_admitted(self):
        s = self.registry["summary"]
        self.assertEqual(s["class_counts"], {"A": 30, "B": 35, "C": 69, "D": 6})
        self.assertEqual(s["admitted_to_training"], 30)
        self.assertEqual(s["admitted_groups"], ["T02", "T03", "T05", "T06", "T08"])
        self.assertEqual(len(s["admitted_harvests"]), 1)
        for r in self.registry["records"]:
            self.assertEqual(r["admitted_to_development_training"], r["classification"] == "A")

    def test_every_rejected_record_has_an_explicit_reason(self):
        for r in self.registry["records"]:
            if not r["admitted_to_development_training"]:
                self.assertTrue(r["failed_admission_criteria"])

    def test_exposure_is_not_a_rate_and_is_parsed(self):
        self.assertEqual(dc._exposure("Cal; 5 C; supplied 10ppm ethylene (not rate)"), 10.0)
        self.assertEqual(dc._exposure("Cal; 20 C; supplied Air ethylene (not rate)"), 0.0)
        self.assertIsNone(dc._exposure("no exposure stated"))

    def test_value_mismatch_with_verified_load_stops_the_stage(self):
        altered = copy.deepcopy(primary())
        altered[0][legacy.TARGET] += 0.5
        with self.assertRaises(StageError):
            dc.build_registry(altered, self.histories)

    def test_volumetric_unit_record_would_not_be_admitted(self):
        rows = legacy.p4.read_rows(dc.PATHS["phase4_data"] / "compatibility.csv")
        a = next(r for r in rows if r["classification"] == "A")
        checks = dc._criteria(dict(a, native_unit="uL/kg/h", canonical_value_nmol_kg_s="not converted"), {},
                              {r["observation_id"] for r in primary()}, set(self.histories),
                              {r["observation_id"]: r for r in primary()})
        self.assertEqual(checks["native_unit_flux"][0], "fail")
        self.assertEqual(checks["canonical_conversion_accepted"][0], "fail")


if __name__ == "__main__":
    unittest.main()
