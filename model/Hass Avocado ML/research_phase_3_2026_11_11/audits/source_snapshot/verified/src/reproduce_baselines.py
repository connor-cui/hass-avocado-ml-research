"""Reproduce historical evidence without executing a writer in an older experiment."""

from datetime import datetime
import json
import sys

from phase3_common import (HERE, HASS, PREVIOUS, TARGET, check_preservation, group_names, load_data,
                           mechanism_prediction, read_table, sha256, split, summarize, verified_histories,
                           write_json, write_table)
from capacity_models import calibrate
from Hass_Avocado_Models import catalog, load_model
import numpy as np
from threadpoolctl import threadpool_limits


def main():
    primary, extra, _, reference, input_hashes, _ = load_data()
    histories = verified_histories()
    assert len(primary) == 30 and len(extra) == 25 and len(group_names(primary)) == 5
    assert len({r["harvest"] for r in primary}) == 1
    assert all(r["unit"] == "nmol/kg/s" and r["source_day"] == r["storage_day"] and r["temperature_C"] == r["assay_temperature_C"] for r in primary)
    by_id = {r["observation_id"]: r for r in primary}
    rows = []
    for row in reference:
        actual = by_id[row["observation_id"]]
        assert float(row["observed"]) == actual[TARGET] and row["barrel"] == actual["barrel"]
        rows.append({"scope": "historical", "task": "full measured replay", "model": row["model"], "barrel": actual["barrel"],
                     "observation_id": actual["observation_id"], "temperature_C": actual["temperature_C"], "day": actual["storage_day"],
                     "observed": actual[TARGET], "prediction": float(row["predicted"])})
    fits = {}
    with threadpool_limits(limits=1):
        for held in group_names(primary):
            real, test = split(primary, (held,))
            fitted = calibrate(real, histories)
            fits[held] = fitted
            for row in test:
                value = mechanism_prediction(row, task="replay", histories=histories)
                expected = next(r["prediction"] for r in rows if r["model"] == "V0" and r["observation_id"] == row["observation_id"])
                np.testing.assert_allclose(value, expected, atol=2e-7, rtol=2e-6)
                for name, parameters in (("Causal V0", (0.49,1.36,.35,.09,.10)), ("Latest capacity refit", fitted["parameters"])):
                    rows.append({"scope": "latest causal", "task": "causal measured replay", "model": name, "barrel": held,
                                 "observation_id": row["observation_id"], "temperature_C": row["temperature_C"], "day": row["storage_day"],
                                 "observed": row[TARGET], "prediction": mechanism_prediction(row, parameters, "replay", histories, causal=True)})
            print(f"Historical capacity reproduced: held {held}", flush=True)
        named = [entry for entry in catalog() if entry["named_copy"]]
        saved = read_table(PREVIOUS / "results/verified/predictions.csv")
        for entry in named:
            fitted = load_model(entry["name"])
            test = [r for r in primary if r["barrel"] == entry["held_out_barrel"]]
            predicted = fitted.predict([{k:v for k,v in r.items() if k != TARGET} for r in test])[0]
            expected = {r["observation_id"]: float(r["predicted"]) for r in saved if r["task"] == entry["task"]
                        and r["model"] == entry["label"] and r["fold"] == entry["held_out_barrel"] and r["role"] == "test"}
            np.testing.assert_allclose(predicted, [expected[r["observation_id"]] for r in test], atol=1e-12)
    macro, barrels = summarize(rows)
    expected_scores = {"V0": .1656885879646405, "V1": .1712077183892729, "V2": .17276853202334844,
                       "Causal V0": .16964246421784218, "Latest capacity refit": .16079438474161817}
    for score in macro: np.testing.assert_allclose(score["macro_mae"], expected_scores[score["model"]], atol=2e-7)
    warm_training = [r for r in primary if r["temperature_C"] != 20.]
    warm_fit = calibrate(warm_training, histories)
    for name, parameters, expected in (("Causal V0", (0.49,1.36,.35,.09,.10), .3369893890886474),
                                       ("Latest capacity refit", warm_fit["parameters"], .3556269107728416)):
        errors = [np.mean([abs(mechanism_prediction(r, parameters, "replay", histories, causal=True)-r[TARGET])
                           for r in primary if r["barrel"] == b]) for b in ("T02","T03")]
        np.testing.assert_allclose(np.mean(errors), expected, atol=2e-7)
    write_table(HERE / "results/baseline_predictions.csv", rows)
    write_table(HERE / "results/baseline_metrics.csv", macro)
    write_table(HERE / "results/baseline_per_barrel.csv", barrels)
    write_table(HERE / "data/primary_observations.csv", primary)
    write_json(HERE / "audits/baseline_reproduction.json", {"passed":True, "finished_local": datetime.now().astimezone().isoformat(),
        "command":[sys.executable,*sys.argv], "historical_scores":expected_scores, "named_models_reopened":len(named),
        "fresh_capacity_fits":fits, "warm_transfer_fit":warm_fit,
        "source_hashes":{str(p):sha256(p) for p in HERE.joinpath("src").glob("*.py")}, "input_hashes":input_hashes,
        "protected_files_unchanged":check_preservation(),
        "evidence": "V0 equations and latest capacity were rerun. V1/V2 historical metrics were recalculated from archived predictions, not retrained."})
    print(json.dumps(macro,indent=2))


if __name__ == "__main__": main()
