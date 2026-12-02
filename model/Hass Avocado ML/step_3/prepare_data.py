
"""Load the audited, measured-input Hass barrels and the read-only Step 2 code."""

import csv
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
STEP2 = HERE.parent / "step_2"
sys.path.insert(0, str(STEP2))

from run_step_2 import LOCKED, READY, barrels, inputs, observations


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_sources(audit):
    audit = audit.resolve()
    ledger, coverage, hashes = inputs(audit)
    step2_results = STEP2 / "results"
    protocol_path = step2_results / "locked_protocol.json"
    protocol = json.loads(protocol_path.read_bytes())
    if protocol["selection"] != "capacity_only" or tuple(protocol["primary_barrels"]) != READY:
        raise ValueError("Step 2 model choice or primary scope changed.")
    if any(digest(Path(path)) != expected for path, expected in protocol["inputs_sha256"].items()):
        raise ValueError("A frozen Step 2 input differs from its published hash.")
    for name, expected in protocol["development_sha256"].items():
        if digest(step2_results / name) != expected:
            raise ValueError(f"Frozen Step 2 output changed: {name}")
    hashes[str(protocol_path)] = digest(protocol_path)
    hashes.update({str(path): digest(path) for path in sorted(HERE.glob("*.py"))})
    return ledger, coverage, protocol, hashes


def primary_data(ledger, coverage):
    groups = observations(ledger, coverage, READY, "3")
    result = barrels(groups, coverage, READY)
    if sum(len(b.days) for b in result) != 30:
        raise ValueError("The primary response count changed.")
    return {b.name: b for b in result}


def locked_data(ledger, coverage, protocol):
    # The evaluation entry point calls this only after checking the saved training freeze.
    groups = observations(ledger, coverage, LOCKED, "8B")
    if sum(map(len, groups.values())) != 10:
        raise ValueError("The locked response count changed.")
    return {name: barrels(groups, coverage, LOCKED, scenarios)
            for name, scenarios in protocol["locked_scenarios"].items()}


def protocol_context(barrel, coverage):
    return {"temperature": barrel.temperature_C, "inlet": barrel.inlet,
            "flow": coverage[barrel.name]["flow_mL_min"]}


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")


def run_folder(name, *, figures=False):
    parent = HERE / ("figures" if figures else "results")
    path = (parent / name).resolve()
    if path.parent != parent.resolve():
        raise ValueError("Use a run name with no directory segments.")
    return path

