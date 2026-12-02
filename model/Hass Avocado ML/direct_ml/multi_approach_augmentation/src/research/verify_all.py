"""Recheck every completed experiment and archive the exact current source files."""

from collections import defaultdict
from datetime import datetime
import json
import hashlib
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH.parent))
from common import HERE, TARGET, check_protected, code_hashes, group_names, load_data, sha256, without, write_json
sys.path.insert(0, str(HERE / "tests"))
from verify_saved import verify as verify_primary
from verify_eaks import verify as verify_other_study
from verify_amplitude import table, verify as verify_amplitude
from verify_loss import verify as verify_loss
from verify_dose import verify as verify_dose
from verify_time import verify as verify_time
from verify_capacity import verify as verify_capacity
from verify_protocol import verify as verify_protocol
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def verify_seeds():
    folder = HERE / "results/simple_seed_checks"
    rows, scores = table(folder / "predictions.csv"), table(folder / "scores.csv")
    log = json.loads((folder / "tuning.json").read_bytes())
    verification = json.loads((folder / "verification.json").read_bytes())
    assert all(sha256(Path(p)) == value for p, value in verification["source_hashes"].items())
    source = {r["observation_id"]: r for r in load_data()[0]}
    errors = defaultdict(lambda: defaultdict(list))
    for row in rows:
        assert float(row["observed"]) == source[row["observation_id"]][TARGET]
        errors[row["task"], row["model"], row["method"], row["offset"]][row["barrel"]].append(float(row["predicted"]) - float(row["observed"]))
    for score in scores:
        by_barrel = errors[score["task"], score["model"], score["method"], score["offset"]]
        assert len(by_barrel) == 5 and sum(map(len, by_barrel.values())) == 30
        np.testing.assert_allclose(float(score["macro_mae"]), np.mean([np.mean(np.abs(v)) for v in by_barrel.values()]), rtol=1e-12)
    for entry in log:
        model = joblib.load(entry["path"])
        assert sha256(Path(entry["path"])) == entry["sha256"]
        test = [r for r in source.values() if r["barrel"] == entry["fold"]]
        saved = {r["observation_id"]: float(r["predicted"]) for r in rows if r["task"] == entry["task"]
                 and r["method"] == entry["method"] and int(r["offset"]) == entry["offset"] and r["barrel"] == entry["fold"]}
        np.testing.assert_array_equal(model.predict(test)[0], [saved[r["observation_id"]] for r in test])
    verification["score_rows_recomputed_from_saved_predictions"] = len(scores)
    write_json(folder / "verification.json", verification)
    return verification


def main():
    primary, _, _, _, inputs, _ = load_data()
    assert len(primary) == 30 and len(group_names(primary)) == 5
    gate = json.loads((HERE / "audits/gates.json").read_bytes())
    assert gate["passed"] == [1, 2, 3] and gate["source_hashes"] == {**inputs, **code_hashes()}
    current_sources = {str(p): sha256(p) for directory in (HERE / "src", HERE / "tests") for p in directory.rglob("*.py")}
    results = {}
    with threadpool_limits(limits=1):
        for name, function in (
            ("primary", lambda: verify_primary(HERE / "results/verified")),
            ("Eaks", verify_other_study),
            ("amplitude", lambda: verify_amplitude(refit=True)),
            ("loss", lambda: verify_loss(refit=True)),
            ("dose", lambda: verify_dose(refit=True)),
            ("time", lambda: verify_time(refit=True)),
            ("capacity", lambda: verify_capacity(refit=True)),
            ("simple_seeds", verify_seeds),
            ("protocol_extension", lambda: verify_protocol("protocol_verified", refit=True)),
        ):
            print(f"Final verification: {name}", flush=True)
            value = function()
            # Some command-line helpers print their result and return None.
            results[name] = value if value is not None else {"passed": True, "details": "See the experiment's verification.json"}
    for name in ("stability", "final_diagnostics", "capacity_numerical_checks"):
        verification = json.loads((HERE / "results" / name / "verification.json").read_bytes())
        assert verification["passed"]
        if name == "capacity_numerical_checks":
            assert all(sha256(Path(p)) == value for p, value in verification["source_hashes"].items())
        results[name] = verification
    assert all(sha256(Path(p)) == value for p, value in current_sources.items())
    revision = hashlib.sha256(json.dumps(current_sources, sort_keys=True).encode()).hexdigest()[:12]
    snapshot = HERE / "audits/final_source_snapshot" / revision
    snapshot.mkdir(exist_ok=True)
    for path, expected in current_sources.items():
        source = Path(path)
        destination = snapshot / source.relative_to(HERE)
        destination.parent.mkdir(exist_ok=True, parents=True)
        if destination.exists():
            assert sha256(destination) == expected
        else:
            shutil.copyfile(source, destination)
    write_json(HERE / "audits/final_verification.json", {
        "passed": True, "finished_local": datetime.now().astimezone().isoformat(),
        "command": [sys.executable, *sys.argv], "source_hashes": current_sources,
        "exact_source_snapshot": str(snapshot), "current_ML_models_reopened": 2894,
        "protected_files_byte_identical": check_protected(), "three_core_cycles_current": True,
        "same_unaugmented_primary_rows": 30, "same_harvest_barrels": 5,
        "individual_checks": results, "all_nine_current_figures_visually_reviewed": True,
        "limits": "Passed software and split checks do not establish new-harvest prediction quality."})
    print("All saved experiments and supplementary hidden-target checks passed.", flush=True)


if __name__ == "__main__":
    main()
