"""The adapted SITAR copy equals the parent at 25 C with equal quality weights (AI-written, Claude)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import momotaro  # noqa: F401
import numpy as np
from momotaro import sitar as SI, data as D
from model.ailsa_craig import baseline_sitar as BS


def synth(rng):
    out = []
    for i, (e, n, sh) in enumerate([("A1", 20, 0), ("A1", 18, 2), ("A1", 15, -1), ("A3", 15, 1), ("A3", 12, 3)]):
        t = np.arange(n, dtype=float)
        z = np.log(0.2 + 30 / (1 + np.exp(-(t - 8 - sh))) + 0.1) + rng.normal(0, 0.1, n)
        y = np.exp(z) - 0.1
        out.append({"id": f"s{i}", "experiment": e, "lab": e, "temp": 25.0, "temp_c": 25.0, "t": t, "y": y,
                    "z": np.log(y + 0.1), "quality": "A"})
    return D.add_weights(out)


def test_parity():
    ser = synth(np.random.default_rng(3))
    a = BS.fit_sitar(ser, 5)
    b = SI.fit_sitar(ser, 59.0, 5)
    assert abs(a["nll"] - b["nll"]) < 1e-6 * max(1, abs(a["nll"])), (a["nll"], b["nll"])
    g = np.linspace(0, 19, 50)
    assert np.allclose(a["h"](g), b["h"](g), atol=1e-6)


def test_breaker_and_axis():
    ser = synth(np.random.default_rng(3))
    f = SI.fit_sitar(ser, 59.0, 5)
    t25 = SI.t_breaker(f, 25.0)
    t20 = SI.t_breaker(f, 20.0)
    assert 0 < t25 < t20                        # slower at 20 C
    assert abs(t20 / t25 - 1 / SI.arrhenius_factor(20.0, 59.0)) < 0.01
    assert SI.arrhenius_factor(15.0, 59.0) < 1


if __name__ == "__main__":
    test_parity(); test_breaker_and_axis(); print("sitar tests passed")
