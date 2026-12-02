
"""Check the Ridge cap, exact V1 fallback, and nested barrel separation."""

import argparse
import csv
from dataclasses import replace
import json
import math
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
STEP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STEP))

import numpy as np

from hybrid_v2 import predict
from prepare_data import STEP2, load_sources, primary_data, run_folder
from train_v2 import Training


class CorrectionTests(unittest.TestCase):
    def setUp(self):
        self.model = {"kind": "ridge", "rate_scale": 1., "cap": math.log(1.25),
                      "coefficients": [100., 0., 0.], "center": [0., 0.], "spread": [1., 1.],
                      "support": {"temperature": [5, 20], "inlets": ["1"], "flows": ["100"],
                                  "hull": [[1, 0, -3], [-1, 0, 0], [0, 1, -8], [0, -1, 0]]}}
        self.context = {"temperature": 10, "inlet": "1", "flow": "100"}

    def test_cap_and_nonnegative_output(self):
        base = np.array([0., .2, 1.])
        days = [0, 1, 2]
        above, flags = predict(self.model, base, days, **self.context)
        np.testing.assert_array_equal(flags, [True, True, True])
        np.testing.assert_allclose(np.log1p(above) - np.log1p(base), self.model["cap"])
        self.model["coefficients"][0] = -100
        below, _ = predict(self.model, base, days, **self.context)
        self.assertTrue(np.all(below >= 0))
        self.assertEqual(below[0], 0.)

    def test_exact_zero_and_outside_support(self):
        base = np.array([.2, 1.])
        for context, days in (({**self.context, "flow": "30–40"}, [1, 2]), (self.context, [9, 10]),
                              ({**self.context, "inlet": "10"}, [1, 2])):
            prediction, supported = predict(self.model, base, days, **context)
            np.testing.assert_array_equal(prediction, base)
            self.assertFalse(supported.any())
        self.model["kind"] = "zero"
        prediction, supported = predict(self.model, base, [1, 2], **self.context)
        np.testing.assert_array_equal(prediction, base)
        self.assertTrue(supported.all())

    def test_invalid_efflux_is_rejected(self):
        with self.assertRaises(ValueError):
            predict(self.model, [-.1], [0], **self.context)


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def audit_saved(audit_dir, run):
    ledger, coverage, _, hashes = load_sources(audit_dir)
    output = run_folder(run)
    frozen = json.loads((output / "frozen_model.json").read_bytes())
    assert hashes == frozen["source_sha256"]
    data = primary_data(ledger, coverage)
    names = set(data)
    log = json.loads((output / "fit_log.json").read_bytes())
    for fold, fitted in log["folds"].items():
        held = {fold} if fold in names else {n for n in data if data[n].temperature_C == int(fold[:-1])}
        assert set(fitted["training_barrels"]) == names - held
    for row in read(output / "cross_fitted_residual_inputs.csv"):
        parents = set(row["base_fit_barrels"].split(","))
        partition = set(row["partition"].split(","))
        assert partition <= names and parents == partition - {row["residual_barrel"]}
        assert row["observation_id"] in data[row["residual_barrel"]].ids

    # Change an outer test response without changing its inputs or any training observations.
    held = "T02"
    train = tuple(n for n in data if n != held)
    poisoned = dict(data)
    poisoned[held] = replace(data[held], observed=data[held].observed + 100)
    repeated = Training(poisoned, coverage).train(train)
    assert repeated == log["folds"][held], "A held-out response changed the trained pipeline."

    rows = read(output / "comparison/predictions.csv")
    paired = {}
    for row in rows:
        key = tuple(row[k] for k in ("scope", "fold", "observation_id"))
        by_model = paired.setdefault(key, {})
        assert row["model"] not in by_model
        by_model[row["model"]] = row
        assert float(row["predicted"]) >= 0 and math.isfinite(float(row["predicted"]))
        assert row["barrel"] not in row["training_barrels"].split(",")
    for group in paired.values():
        assert set(group) == {"V0", "V1", "V2", "V2_zero", "V2_intercept"}
        assert group["V2_zero"]["predicted"] == group["V1"]["predicted"]
        for model in ("V2", "V2_intercept"):
            if group[model]["inside_support"] == "False":
                assert group[model]["predicted"] == group["V1"]["predicted"]
        if group["V1"]["scope"] == "locked":
            assert group["V2"]["inside_support"] == "False"

    original = read(STEP2 / "results/development_macro_metrics.csv")
    current = read(output / "comparison/macro_metrics.csv")
    for label in ("V0", "V1"):
        old = next(r for r in original if r["scope"] == "heldout_barrel_primary"
                   and r["family"] == "capacity_only" and r["model"] == label)
        new = next(r for r in current if r["scope"] == "outer_barrel" and r["model"] == label)
        np.testing.assert_allclose(float(new["macro_mae"]), float(old["macro_mae"]), rtol=1e-12)
    print("Saved-run checks passed: residual lineage, target poisoning, exact fallback and Step 2 parity.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", type=Path)
    parser.add_argument("--run", default="v2")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CorrectionTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    if args.audit_dir:
        audit_saved(args.audit_dir, args.run)

