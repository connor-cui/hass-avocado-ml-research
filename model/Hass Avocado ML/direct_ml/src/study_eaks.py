"""Run a separate native-unit baseline on the documented Eaks condition curves."""

from collections import defaultdict
import json
import re

import numpy as np
from sklearn.linear_model import Ridge

from learners import fit_scale


def eaks_baseline(ledger):
    source = [r for r in json.loads(ledger.read_bytes())["rows"] if r["reference"].startswith("Eaks (1983)")]
    assert len(source) == 69 and len({r["id"] for r in source}) == 69
    dataset = []
    for row in source:
        assert row["original_unit"] == "µL/kg/h" and row["assay_temp_C"] == 20
        assert row["supplied_ethylene_uL_L"] == "Ethylene-scrubbed flow-through air"
        cold = re.search(r"(\d+) weeks at (\d+)", row["experiment"])
        assert cold or "direct 20" in row["experiment"]
        weeks, temperature = (int(cold[1]), int(cold[2])) if cold else (0, 0)
        assert row["live_time_origin"].startswith("Days after transfer" if cold else "Days after harvest")
        dataset.append({"observation_id": row["id"], "series": row["series"], "study_sheet_row": row["sheet_row"],
                        "study_condition": row["experiment"], "pooled_batch": row["batch"],
                        "clock": row["live_time_origin"], "warm_day": row["source_day"],
                        "cold_days": 7 * weeks, "cold_at_10C": cold is not None and temperature == 10,
                        "near_trace_baseline": row["near_scan_baseline"], "unit": row["original_unit"],
                        "observed": row["original_value"], "include": row["sheet_row"] != 76})
    groups = sorted({r["series"] for r in dataset})
    assert len(groups) == 7 and sum(r["include"] for r in dataset) == 68
    selected = [r for r in dataset if r["include"]]
    predictions = []

    def features(rows):
        return np.array([[r[k] for k in ("warm_day", "cold_days", "cold_at_10C")] for r in rows], dtype=float)

    for held in groups:
        train = [r for r in selected if r["series"] != held]
        test = [r for r in selected if r["series"] == held]
        counts = {name: sum(r["series"] == name for r in train) for name in groups if name != held}
        weights = np.array([len(train) / len(counts) / counts[r["series"]] for r in train])
        target = np.array([r["observed"] for r in train])
        x = features(train)
        scale = fit_scale(x, weights)
        ridge = Ridge(alpha=10).fit(scale.transform(x), target, sample_weight=weights)
        for label, values in (("Mean", np.full(len(test), np.average(target, weights=weights))),
                              ("Ridge alpha 10", ridge.predict(scale.transform(features(test))))):
            for row, value in zip(test, values, strict=True):
                predictions.append(dict(row, model=label, predicted=float(max(0, value)), training_series=",".join(counts)))
    scores = defaultdict(list)
    for row in predictions:
        scores[row["model"], row["series"]].append(abs(row["predicted"] - row["observed"]))
    per_series = [{"model": model, "series": series, "unit": "µL/kg/h", "points": len(errors), "mae": float(np.mean(errors))}
                  for (model, series), errors in scores.items()]
    return dataset, predictions, per_series
