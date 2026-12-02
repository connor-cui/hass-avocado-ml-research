
"""Recheck source locks, split membership, and reported errors from the saved run."""

import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

sys.dont_write_bytecode = True
STEP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STEP))

from run_step_2 import CONDITIONAL, LOCKED, READY, inputs, observations


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def check_metrics(folder, phase):
    rows = read(folder / f"{phase}_predictions.csv")
    base = ("scope", "case", "family", "barrel", "observation_id")
    paired = defaultdict(dict)
    groups = defaultdict(list)
    for row in rows:
        identity = tuple(row[k] for k in base)
        check(row["model"] not in paired[identity], f"Repeated prediction: {identity}")
        paired[identity][row["model"]] = (row["observed"], row["forcing_scenario"], row["storage_day"])
        check(row["solver_status"] == "success" and row["unit"] == "nmol/kg/s"
              and row["task"] == "measured-input replay", f"Invalid prediction row: {identity}")
        error = float(row["predicted"]) - float(row["observed"])
        check(math.isclose(error, float(row["error"]), abs_tol=1e-15), f"Error sign or value differs: {identity}")
        key = tuple(row[k] for k in ("scope", "case", "family", "model", "barrel"))
        groups[key].append(error)
    check(all(set(p) == {"V0", "V1"} and p["V0"] == p["V1"] for p in paired.values()),
          "Models did not receive the same observations and scenario.")
    macro = defaultdict(list)
    for row in read(folder / f"{phase}_barrel_metrics.csv"):
        key = tuple(row[k] for k in ("scope", "case", "family", "model", "barrel"))
        errors = groups.pop(key)
        values = (statistics.mean(map(abs, errors)), math.sqrt(statistics.mean(e * e for e in errors)),
                  statistics.mean(errors))
        check(int(row["points"]) == len(errors) and int(row["missing"]) == 0, f"Coverage mismatch: {key}")
        for name, value in zip(("mae", "rmse", "bias"), values):
            check(math.isclose(float(row[name]), value, abs_tol=1e-14), f"Barrel metric mismatch: {key}")
        macro[key[:-1]].append(values)
    check(not groups, "Some barrels have no metric.")
    for row in read(folder / f"{phase}_macro_metrics.csv"):
        key = tuple(row[k] for k in ("scope", "case", "family", "model"))
        values = macro.pop(key)
        check(len(values) == int(row["barrels"]), f"Incorrect barrel count: {key}")
        for name, per_barrel in zip(("mae", "rmse", "bias"), zip(*values)):
            check(math.isclose(float(row["macro_" + name]), statistics.mean(per_barrel), abs_tol=1e-14),
                  f"Macro metric mismatch: {key}")
    check(not macro, "Some sets have no macro metric.")
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="results")
    parser.add_argument("--audit-dir", required=True, type=Path)
    parser.add_argument("--compare-run")
    args = parser.parse_args()
    folder = STEP / args.run
    ledger, coverage, hashes = inputs(args.audit_dir.resolve())
    protocol = json.loads((folder / "locked_protocol.json").read_bytes())
    check(protocol["inputs_sha256"] == hashes, "Input or source file changed after the freeze.")
    fit_log = json.loads((folder / "fit_attempts.json").read_bytes())
    for family in fit_log["primary"].values():
        for held, fitted in family["folds"].items():
            check(set(fitted["train_barrels"]) == set(READY) - {held}, "Whole-barrel fold changed.")
    for entry in fit_log["conditional"].values():
        check(set(entry["fit"]["train_barrels"]) == set(READY + CONDITIONAL), "Conditional training set changed.")
    for name in protocol["development_sha256"]:
        check(digest(folder / name) == protocol["development_sha256"][name], f"Development output changed: {name}.")
    check(json.loads((folder / "locked_checks.json").read_bytes())["protocol_sha256"] ==
          digest(folder / "locked_protocol.json"), "Locked scores were made under a different protocol.")

    # Deliberately poison the locked responses in memory. Development must select identical input rows.
    data = json.loads(ledger.read_bytes())
    for row in data["rows"]:
        if row["figure"] == "8B":
            row["original_value"] = "poisoned held-out target"

    class TestLedger:
        def read_bytes(self):
            return json.dumps(data).encode()

    names = READY + CONDITIONAL + ("T07",)
    check(observations(TestLedger(), coverage, names, "3") == observations(ledger, coverage, names, "3"),
          "A locked target changed the development rows.")
    check(set(protocol["locked_barrels"]) == set(LOCKED), "Locked barrels changed.")
    counts = {phase: check_metrics(folder, phase) for phase in ("development", "locked")}
    if args.compare_run:
        repeat = STEP / args.compare_run
        for path in folder.iterdir():
            if path.suffix in (".csv", ".json"):
                check(path.read_bytes() == (repeat / path.name).read_bytes(), f"Rerun differs: {path.name}")
    print("Verified whole-barrel splits, locked-target isolation, source hashes and score formulas.")
    print(f"Prediction rows recomputed by the audit: {counts}.")


if __name__ == "__main__":
    main()

