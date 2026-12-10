"""The external loader refuses test series without the scoring lock (brief Phase 4). AI-written (Claude)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import momotaro  # noqa: F401
from momotaro import data as D


def test_refuses_without_lock():
    assert not D.LOCK.exists(), "the scoring lock must not exist before scoring day"
    for sid in D.TEST_IDS:
        try:
            D.load_external(sid)
        except PermissionError:
            continue
        raise AssertionError(f"{sid} loaded without the lock")


def test_weights_sum_to_n():
    import numpy as np
    fake = [{"id": f"x{i}", "experiment": e, "t": np.arange(n), "quality": q}
            for i, (e, n, q) in enumerate([("A1", 20, "B"), ("A1", 21, "B"), ("A3", 15, "A"), ("A3", 4, "C")])]
    D.add_weights(fake)
    tot = sum(s["v"] * s["w"].sum() for s in fake)
    assert abs(tot - sum(len(s["t"]) for s in fake)) < 1e-9
    a1 = sum(s["v"] for s in fake if s["experiment"] == "A1")
    a3_q = [s["v"] for s in fake if s["experiment"] == "A3"]
    assert abs(a3_q[0] - 2 * a3_q[1]) < 1e-12          # quality C weighs half
    assert a1 > 0


if __name__ == "__main__":
    test_refuses_without_lock(); test_weights_sum_to_n(); print("loader tests passed")
