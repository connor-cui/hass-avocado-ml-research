"""Compatibility adapter: import the verified Phase 4 implementation from its ORIGINAL location.

Why an adapter instead of a copy that executes:
* The eight-state Gwanpua mechanism (step_2/mechanism.py), the Phase 3 capacity refit,
  the direct-ML learners and the Phase 4 augmentation/weighting code are verified, hashed
  scientific references. Executing them in place guarantees we run the exact audited code.
* Frozen joblib models pickle classes by module name (methods.LearnedModel,
  phase3_methods.MechanisticModel, fit_models.*). Loading them requires these module names
  on sys.path, which this adapter provides.
* A byte-identical, hash-checked copy is kept in reference_code/ for reading and navigation
  (see source_registry.snapshot_reference_code); it is not what runs.

Nothing here writes to the protected folders: bytecode writing is disabled before any import.
Every Phase 4 function that would write inside Phase 4 (experiment.run, verify_experiment.run,
check_external.run, freeze_models.run) is NOT called. Their logic is reproduced in this package
with outputs redirected to this project's results/RUN_ID folder.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True  # must precede every protected import

from pathlib import Path

from .common import PATHS

_PHASE4_SRC = str(PATHS["phase4_src"])
if _PHASE4_SRC not in sys.path:
    sys.path.insert(0, _PHASE4_SRC)

import phase4_common as p4  # noqa: E402  (adds Phase 3, direct_ml and .deps paths)
import methods  # noqa: E402
import metrics as p4_metrics  # noqa: E402
import phase3_methods  # noqa: E402
import phase3_common  # noqa: E402
from run_phase3 import folds  # noqa: E402
from predict_frozen import checked_rows  # noqa: E402
from external_contract_v3 import native_to_nmol  # noqa: E402
from build_data import verified_histories, outlet_prefix  # noqa: E402
import external as p4_external  # noqa: E402
import check_external as p4_check_external  # noqa: E402

TARGET = p4.TARGET
load_data = p4.load_data
split = p4.split
group_names = p4.group_names
group_weights = p4.group_weights
check_sources = p4.check_sources
PUBLISHED = p4.PUBLISHED
calculate = p4_metrics.calculate
options = methods.options
fit = methods.fit
generate = methods.generate
LearnedModel = methods.LearnedModel
MODEL_MAP = methods.MODEL_MAP
PROTOCOL = methods.PROTOCOL
MechanisticModel = phase3_methods.MechanisticModel
initialized_prediction = phase3_methods.initialized_prediction
mechanism_values = phase3_methods.mechanism_values
mechanism_prediction = phase3_common.mechanism_prediction
PHASE4 = p4.HERE


def loaded_protected_modules() -> dict[str, str]:
    """Return {module name: file} for every module executed from the historical Hass project."""
    root = PATHS["hass_ml"].resolve()
    result = {}
    for name, module in list(sys.modules.items()):
        file = getattr(module, "__file__", None)
        if not file:
            continue
        path = Path(file).resolve()
        if path.is_relative_to(root) and ".deps" not in path.parts:
            result[name] = str(path)
    return dict(sorted(result.items()))


def clear_caches() -> None:
    """Empty in-memory fit/generation caches so a re-fit cannot reuse earlier results."""
    methods.GENERATION_CACHE.clear()
    phase3_methods.FIT_CACHE.clear()


def blind(rows):
    """Remove the measured target from rows before any prediction call."""
    return [{k: v for k, v in r.items() if k != TARGET} for r in rows]
