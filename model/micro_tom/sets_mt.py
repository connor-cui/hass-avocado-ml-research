"""Micro-Tom series sets: primary and the protocol's named quality / structure sets (protocol v1.0 sections 6, 12).

AI-written (Claude), 2026-12-13. Sets are computed from series_meta.csv (design facts and labels), never from values.
Only series with an agreed final digitisation (present in Micro_Tom_Integrated.csv) are included.
"""
from __future__ import annotations

import pandas as pd

from model.micro_tom import data_mt as D


def _meta():
    m = D.load_meta()
    have = set(pd.read_csv(D.INTEGRATED)["series_id"]) if D.INTEGRATED.exists() else set()
    return m[m["series_id"].isin(have) & m["role"].isin(["scored", "fit"])]


def _ids(m):
    return m["series_id"].tolist()


def build_sets():
    m = _meta()
    lab = m["labels"].fillna("")
    sets = {"primary": _ids(m)}
    for label in ["mock", "sparse", "T-unstated", "dig-disagree", "units-unresolved"]:
        sets[f"without_{label}"] = _ids(m[~lab.str.contains(label, regex=False)])
    return sets


class _Lazy(dict):
    def __missing__(self, key):
        self.update(build_sets())
        return dict.__getitem__(self, key)


SETS = _Lazy()


def scored_ids():
    m = _meta()
    return m.loc[m["role"] == "scored", "series_id"].tolist()


def folds():
    """Development scoring folds: clusters with at least one scored series with >= 4 points."""
    d = pd.read_csv(D.INTEGRATED)
    n = d.groupby("series_id").size()
    m = _meta()
    ok = m[(m["role"] == "scored") & m["series_id"].map(lambda s: n.get(s, 0) >= 4)]
    return sorted(ok["cluster"].unique())
