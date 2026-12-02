
"""Train and freeze a barrel-cross-fitted Ridge residual model."""

import argparse
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True

import numpy as np
from scipy.spatial import ConvexHull, QhullError

from prepare_data import load_sources, primary_data, protocol_context, run_folder, write_csv, write_json, digest
from calibration import fit
from mechanism import PUBLISHED, simulate
from hybrid_v2 import features, predict

PENALTIES = (0.1, 1.0, 10.0)
CAP = math.log(1.25)
MIN_RATE_SCALE = .001
MODELS = ("V0", "V1", "V2_zero", "V2_intercept", "V2")


def fit_correction(base, day, observed, weights, contexts, kind, penalty):
    # The scale, features and error all come from this training partition.
    scale = max(MIN_RATE_SCALE, float(np.median(observed)))
    x = features(base, day, scale)
    center = np.average(x, weights=weights, axis=0)
    spread = np.sqrt(np.average((x - center)**2, weights=weights, axis=0))
    spread[spread == 0] = 1
    temperature = [c["temperature"] for c in contexts]
    support = {"temperature": [min(temperature), max(temperature)],
               "inlets": sorted({c["inlet"] for c in contexts}),
               "flows": sorted({c["flow"] for c in contexts}), "hull": []}
    try:
        support["hull"] = ConvexHull(x).equations.tolist()
    except QhullError:
        # A flat training cloud gives no two-feature support for applying a correction.
        pass
    design = np.ones((len(x), 1))
    if kind == "ridge":
        design = np.column_stack((design, (x - center) / spread))
    target = np.log1p(observed / scale) - x[:, 0]
    gram = design.T @ (weights[:, None] * design)
    coefficients = np.zeros(design.shape[1])
    if kind != "zero":
        coefficients = np.linalg.solve(gram + penalty * np.eye(design.shape[1]),
                                       design.T @ (weights * target))
    return {"kind": kind, "penalty": penalty, "coefficients": coefficients.tolist(),
            "rate_scale": scale, "cap": CAP, "center": center.tolist(), "spread": spread.tolist(),
            "support": support}


class Training:
    def __init__(self, data, coverage):
        self.data = data
        self.coverage = coverage
        self.fits = {}
        self.cross_fits = {}

    def base(self, names):
        if names not in self.fits:
            self.fits[names] = fit([self.data[name] for name in names], "capacity_only")
        return self.fits[names]["parameters"]

    def cross_fit(self, names):
        if names not in self.cross_fits:
            rows = []
            for held in names:
                fit_names = tuple(n for n in names if n != held)
                barrel = self.data[held]
                _, base = simulate(barrel.days, barrel.temperature, barrel.chamber, self.base(fit_names))
                for oid, day, y, q in zip(barrel.ids, barrel.days, barrel.observed, base):
                    rows.append({"residual_barrel": held, "observation_id": oid, "storage_day": float(day),
                                 "observed": float(y), "cross_fitted_v1": float(q),
                                 "base_fit_barrels": ",".join(fit_names), "partition": ",".join(names),
                                 "weight": 1 / len(names) / len(base)})
            self.cross_fits[names] = rows
        return self.cross_fits[names]

    def correction(self, names, kind, penalty):
        rows = self.cross_fit(names)
        context = [protocol_context(self.data[n], self.coverage) for n in names]
        columns = [np.array([row[k] for row in rows])
                   for k in ("cross_fitted_v1", "storage_day", "observed", "weight")]
        return fit_correction(*columns, context, kind, penalty)

    def tune(self, names):
        # Each inner test barrel is left out of the base fit, residuals and feature transforms.
        trials = []
        for kind in ("ridge", "intercept"):
            for penalty in PENALTIES:
                errors = []
                for test_name in names:
                    train = tuple(n for n in names if n != test_name)
                    test = self.data[test_name]
                    _, base = simulate(test.days, test.temperature, test.chamber, self.base(train))
                    correction = self.correction(train, kind, penalty)
                    predicted, _ = predict(correction, base, test.days, **protocol_context(test, self.coverage))
                    errors.append(float(np.mean(np.abs(predicted - test.observed))))
                trials.append({"kind": kind, "penalty": penalty, "inner_macro_mae": float(np.mean(errors))})
        chosen = {kind: min((r for r in trials if r["kind"] == kind),
                            key=lambda r: (round(r["inner_macro_mae"], 12), -r["penalty"]))
                  for kind in ("ridge", "intercept")}
        return chosen, trials

    def train(self, names):
        chosen, trials = self.tune(names)
        correction = self.correction(names, "ridge", chosen["ridge"]["penalty"])
        intercept = self.correction(names, "intercept", chosen["intercept"]["penalty"])
        zero = self.correction(names, "zero", 0)
        return {"training_barrels": list(names), "v1_parameters": self.base(names),
                "models": {"V2": correction, "V2_intercept": intercept, "V2_zero": zero},
                "inner_trials": trials}


def predictions(barrels, fitted, coverage, scope, fold, *, labels=MODELS):
    rows = []
    for barrel in barrels:
        if barrel.name in fitted["training_barrels"]:
            raise ValueError(f"Held-out barrel {barrel.name} appears in training.")
        reference = None
        base = None
        if "V0" in labels:
            _, reference = simulate(barrel.days, barrel.temperature, barrel.chamber, PUBLISHED)
        if any(label != "V0" for label in labels):
            _, base = simulate(barrel.days, barrel.temperature, barrel.chamber, fitted["v1_parameters"])
        context = protocol_context(barrel, coverage)
        for label in labels:
            supported = np.zeros(len(barrel.days), dtype=bool)
            if label == "V0":
                prediction = reference
            elif label == "V1":
                prediction = base
            else:
                prediction, supported = predict(fitted["models"][label], base, barrel.days, **context)
            for i, (oid, day, observed) in enumerate(zip(barrel.ids, barrel.days, barrel.observed)):
                rows.append({"task": "measured-input replay", "scope": scope, "fold": fold,
                             "barrel": barrel.name, "series_id": barrel.series, "observation_id": oid,
                             "storage_day": float(day), "temperature_C": barrel.temperature_C,
                             "forcing_scenario": barrel.scenario, "unit": "nmol/kg/s",
                             "model": label, "observed": float(observed), "predicted": float(prediction[i]),
                             "v1_efflux": float(base[i]) if label != "V0" else None, "inside_support": bool(supported[i]) if label.startswith("V2") else None,
                             "correction_applied": bool(prediction[i] != base[i]) if label.startswith("V2") else None,
                             "training_barrels": ",".join(fitted["training_barrels"]) if label != "V0" else ""})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", required=True, type=Path)
    parser.add_argument("--run", default="v2")
    args = parser.parse_args()
    ledger, coverage, old_protocol, hashes = load_sources(args.audit_dir)
    output = run_folder(args.run)
    output.mkdir()
    data = primary_data(ledger, coverage)
    names = tuple(data)
    training = Training(data, coverage)
    rows, folds = [], {}
    partitions = [("outer_barrel", name, (name,)) for name in names]
    for temperature in (10, 20):
        held = tuple(name for name, b in data.items() if b.temperature_C == temperature)
        partitions.append(("temperature_stress", f"{temperature}C", held))
    for scope, fold, test in partitions:
        train = tuple(n for n in names if n not in test)
        print(f"{scope} {fold}: train {', '.join(train)}", flush=True)
        fitted = training.train(train)
        folds[fold] = fitted
        rows.extend(predictions([data[n] for n in test], fitted, coverage, scope, fold))
    print("Freezing the full development fit before opening Figure 8B targets.", flush=True)
    full = training.train(names)
    np.testing.assert_allclose(full["v1_parameters"], old_protocol["selected_primary_parameters"], rtol=1e-8)
    write_csv(output / "development_predictions.csv", rows)
    write_csv(output / "cross_fitted_residual_inputs.csv",
              [r for key in sorted(training.cross_fits) for r in training.cross_fits[key]])
    write_json(output / "fit_log.json", {"folds": folds, "base_fits": list(training.fits.values())})
    write_json(output / "frozen_model.json", {
        "task": "measured-input replay", "family": "capacity_only", "models": full,
        "penalty_grid": list(PENALTIES), "cap": CAP, "features": ["log1p_v1_efflux", "storage_day"],
        "unit": "nmol/kg/s", "locked_scenarios": old_protocol["locked_scenarios"],
        "source_sha256": hashes, "python": sys.version.split()[0], "numpy": np.__version__,
        "development_sha256": {p.name: digest(p) for p in sorted(output.iterdir()) if p.is_file()},
    })


if __name__ == "__main__":
    main()

