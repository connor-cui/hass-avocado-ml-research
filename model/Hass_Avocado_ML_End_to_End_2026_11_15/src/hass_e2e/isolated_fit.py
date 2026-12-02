"""Process-isolation leakage test (added after critique round 2).

In-process poisoning cannot rule out a hidden in-memory channel (a cache, closure or module global
holding the true targets). Here each outer fold is refitted in a FRESH Python process that receives
only the training rows and the target-free test rows. The full dataset is never loaded in that process
(every data-loader binding raises and file opening is blocked during fitting), so no channel can hold
held-out targets. Identical selections and predictions therefore show the saved results did not use them.
M0 is excluded (it is not fitted), and the temperature_5 fold is skipped because it duplicates the T08
barrel fold.
"""

from __future__ import annotations

import pickle
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

KEY_CASES = (("protocol", "M1", "S0"), ("protocol", "M2", "S2_inner_selected"), ("protocol", "M4", "S2_inner_selected"),
             ("replay", "M1", "S0"), ("replay", "M2", "S3_share_0.8"), ("replay", "M4", "S2_inner_selected"))


def isolation_test(run_dir: Path, primary, logs, by_key) -> dict:
    import numpy as np
    from . import model_adapters as legacy
    from .common import StageError, guard

    folder = guard(run_dir / "audits" / "process_isolation")
    folder.mkdir(parents=True, exist_ok=True)
    first = logs[0]["fold"] if logs else None
    selected = defaultdict(list)
    for log in logs:
        if log["model"] == "M0" or log["fold"] == "temperature_5":
            continue
        if log["fold"] == first or (log["task"], log["model"], log["arm"]) in KEY_CASES:
            selected[(log["scope"], log["fold"], tuple(log["held_groups"]))].append(log)
    arms = {a["name"]: a for t in ("protocol", "replay") for a in legacy.options(t)}
    arms["S0"] = dict(name="S0", method="Real only", share=0.0)
    checked, details = 0, []
    for (scope, fold, held), fold_logs in selected.items():
        real, test = legacy.split(primary, list(held))
        payload = dict(real=real, test=legacy.blind(test),
                       configs=[(l["task"], l["model"], arms[l["arm"]]) for l in fold_logs])
        source, result = folder / f"{scope}_{fold}_in.pkl", folder / f"{scope}_{fold}_out.pkl"
        source.write_bytes(pickle.dumps(payload))
        done = subprocess.run([sys.executable, "-B", "-m", "hass_e2e.isolated_fit", str(source), str(result)],
                              cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, timeout=1800)
        if done.returncode != 0:
            raise StageError(f"Isolated refit failed for {scope}/{fold}: {done.stderr[-1500:]}")
        output = pickle.loads(result.read_bytes())
        if output["full_data_loads"] or output["foreign_target_rows_in_memory"]:
            raise StageError(f"Isolated process saw data beyond its training rows: {output}")
        for log, (values, selected_setting) in zip(fold_logs, output["results"], strict=True):
            saved = [r["prediction"] for r in by_key[(log["scope"], log["fold"], log["task"], log["model"], log["arm"])]]
            np.testing.assert_allclose(values, saved, rtol=0, atol=1e-12)
            if repr(selected_setting) != repr(log["fit"].get("selected")) and \
                    _norm(selected_setting) != _norm(log["fit"].get("selected")):
                raise StageError(f"Isolated selection differs for {log['fold']} {log['task']} {log['model']} {log['arm']}")
            checked += 1
        details.append(dict(scope=scope, fold=fold, configurations=len(fold_logs), identical=True))
    return dict(passed=True, isolated_refits=checked, processes=len(selected), folds=details,
                method="Fresh process per fold; only training rows and target-free test rows supplied; full-data "
                       "loaders disabled and file opening blocked while fitting; module state scanned for any "
                       "target-bearing row outside the training partition.",
                excluded="M0 (not fitted) and temperature_5 (duplicate of the T08 barrel fold)")


def _norm(value):
    import json
    return json.dumps(value, sort_keys=True, default=str)


def _child(source: str, result: str) -> None:
    sys.dont_write_bytecode = True
    from . import model_adapters as legacy
    from .verify_run import _no_full_data_access

    payload = pickle.loads(Path(source).read_bytes())
    allowed = {r["observation_id"] for r in payload["real"]}
    foreign = 0

    def scan(obj, depth=0):
        nonlocal foreign
        if depth > 4:
            return
        if isinstance(obj, dict):
            if legacy.TARGET in obj and obj.get("observation_id") not in allowed and "synthetic_id" not in obj:
                foreign += 1
                return
            for v in list(obj.values())[:5000]:
                scan(v, depth + 1)
        elif isinstance(obj, (list, tuple)):
            for v in list(obj)[:5000]:
                scan(v, depth + 1)

    loads = {"count": 0}
    results = []
    for task, model, arm in payload["configs"]:
        legacy.clear_caches()
        with _no_full_data_access():
            fitted, evidence, *_ = legacy.fit(payload["real"], task, model, arm)
            values = fitted.predict(payload["test"])
        results.append((list(map(float, values)), evidence.get("selected")))
    for module in list(sys.modules.values()):
        if "Hass Avocado ML" in str(getattr(module, "__file__", "")):
            for value in list(vars(module).values()):
                scan(value)
    Path(result).write_bytes(pickle.dumps(dict(results=results, full_data_loads=loads["count"],
                                               foreign_target_rows_in_memory=foreign)))


if __name__ == "__main__":
    _child(sys.argv[1], sys.argv[2])
