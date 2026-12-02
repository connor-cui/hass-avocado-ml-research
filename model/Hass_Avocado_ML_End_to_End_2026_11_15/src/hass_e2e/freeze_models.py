"""Full-development research freezes and a byte-level comparison with the saved Phase 4 freeze.

The freeze is a research shortlist (M0 default reference; M1-M4 real-only and inner-selected
Gaussian arms), exactly the Phase 4 definition. Nothing is selected using outer-test results.
"""

from __future__ import annotations

from importlib.metadata import version

from . import model_adapters as legacy  # must precede joblib/threadpoolctl (.deps path)
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from .common import PATHS, guard, read_json, sha256, timestamp, write_json


def freeze(run_dir, primary) -> dict:
    folder = run_dir / "models" / "frozen"
    folder.mkdir(parents=True, exist_ok=True)
    models = {}
    hidden = legacy.blind(primary)
    with threadpool_limits(limits=1):
        for task in ("protocol", "replay"):
            for model_name in ("M0", "M1", "M2", "M3", "M4"):
                arms = [dict(name="S0", method="Real only", share=0.0)]
                if model_name in ("M2", "M3", "M4"):
                    arms.append(next(a for a in legacy.options(task) if a["name"] == "S2_inner_selected"))
                for arm in arms:
                    fitted, evidence, _, _, _ = legacy.fit(primary, task, model_name, arm)
                    identifier = task + "_" + model_name + ("_S2" if arm["name"] != "S0" else "")
                    path = guard(folder / f"{identifier}.joblib")
                    joblib.dump(fitted, path)
                    np.testing.assert_array_equal(fitted.predict(hidden), joblib.load(path).predict(hidden))
                    models[identifier] = dict(path=str(path), sha256=sha256(path), arm=arm["name"], task=task,
                                              model=model_name, selected=evidence.get("selected"))
    phase4 = PATHS["phase4"]
    manifest = dict(
        created_utc=timestamp(), models=models, training_ids=[r["observation_id"] for r in primary],
        training_groups=sorted({r["barrel"] for r in primary}), training_harvests=sorted({r["harvest"] for r in primary}),
        training_studies=sorted({r["source"] for r in primary}), unit="nmol/kg/s", default_reference="protocol_M0",
        comparison_role="Research shortlist, not outer-selected deployable winners", independent_confirmation_complete=False,
        source_hashes={str(p): sha256(p) for p in (phase4 / "src/methods.py", phase4 / "src/phase4_common.py",
                                                   phase4 / "src/external.py")},
        package_versions={p: version(p) for p in ("numpy", "scipy", "scikit-learn", "joblib")},
        protocol_sha256=sha256(phase4 / "audits/protocol.json"),
        accepted_sources_sha256=sha256(phase4 / "audits/accepted_sources_v1.json"),
        run_dir=str(run_dir))
    write_json(folder / "manifest.json", manifest)
    return dict(manifest_path=str(folder / "manifest.json"), models=len(models), **compare_with_phase4(models, primary))


def compare_with_phase4(models, primary) -> dict:
    """Reload the protected Phase 4 frozen models (read-only) and compare predictions on all rows."""
    old = read_json(PATHS["phase4_frozen"] / "manifest.json")["models"]
    hidden = legacy.blind(primary)
    worst, compared, selections = 0.0, 0, {}
    for identifier, entry in models.items():
        if identifier not in old:
            continue
        if sha256(old[identifier]["path"]) != old[identifier]["sha256"]:
            raise AssertionError(f"Phase 4 frozen model changed: {identifier}")
        a = joblib.load(entry["path"]).predict(hidden)  # absolute path inside this run's frozen folder
        b = joblib.load(old[identifier]["path"]).predict(hidden)
        worst = max(worst, float(np.max(abs(a - b))))
        compared += 1
        selections[identifier] = dict(new=entry["selected"], phase4=old[identifier]["fit"].get("selected"))
    return dict(phase4_models_compared=compared, max_abs_prediction_difference_vs_phase4_freeze=worst,
                selections=selections)
