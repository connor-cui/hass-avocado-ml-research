"""Shared test setup: put src/ on sys.path and load the verified primary data once."""

import os
import sys
from functools import lru_cache
from pathlib import Path

sys.dont_write_bytecode = True
PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from hass_e2e import model_adapters as legacy  # noqa: E402

TRIALS = PROJECT / "results" / "_trials" / "tests" / f"pid{os.getpid()}"  # per process: concurrent suites never collide


@lru_cache(maxsize=1)
def primary():
    return legacy.load_data()[0]
