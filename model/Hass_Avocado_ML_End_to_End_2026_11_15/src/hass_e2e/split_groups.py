"""Whole-biological-group outer and inner partitions, written before any fitted operation."""

from __future__ import annotations

from . import model_adapters as legacy
from .common import StageError


def build_splits(primary, profile) -> tuple[list[dict], list[dict]]:
    """Return (outer split rows, inner split rows). Raise if any group or observation crosses a boundary."""
    outer, inner = [], []
    for scope, fold, held in legacy.folds(primary):
        if profile["folds"] != "all" and fold not in profile["folds"]:
            continue
        train, test = legacy.split(primary, held)
        train_groups, test_groups = set(legacy.group_names(train)), set(legacy.group_names(test))
        if train_groups & test_groups or {r["observation_id"] for r in train} & {r["observation_id"] for r in test}:
            raise StageError(f"Group boundary violated in {scope}/{fold}")
        if len(train) + len(test) != len(primary):
            raise StageError("Partition does not cover the eligible population exactly once")
        outer.append(dict(scope=scope, fold=fold, test_groups=",".join(sorted(test_groups)),
                          training_groups=",".join(sorted(train_groups)), training_barrels=len(train_groups),
                          test_barrels=len(test_groups), training_rows=len(train), test_rows=len(test),
                          test_temperatures_C=",".join(sorted({f"{r['temperature_C']:g}" for r in test})),
                          training_ids=[r["observation_id"] for r in train],
                          test_ids=[r["observation_id"] for r in test],
                          harvests=",".join(sorted({r["harvest"] for r in primary}))))
        for validation in sorted(train_groups):
            fit_rows, val_rows = legacy.split(train, [validation])
            inner.append(dict(scope=scope, fold=fold, inner_validation_group=validation,
                              inner_training_groups=",".join(legacy.group_names(fit_rows)),
                              inner_training_rows=len(fit_rows), inner_validation_rows=len(val_rows)))
    return outer, inner
