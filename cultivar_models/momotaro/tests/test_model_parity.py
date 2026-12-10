"""Parity: the Momotaro parameterisation reproduces simulate_ac with the Ailsa Craig shared values (AI-written)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import momotaro  # noqa: F401  (adds the venv and repo root to sys.path)
import json
import numpy as np
import momotaro  # noqa: F401
from momotaro import model as M
from model.ailsa_craig import simulate_ac as S


def test_parity_with_ailsa_craig():
    sh = json.loads(M.AC_FIT.read_text())["shared"]
    t = np.linspace(0, 20, 41)
    for temp in (15.0, 20.0, 25.0):
        ref = S.simulate_efflux(t, sh["Vmax"], sh["kdiff_ref"], sh["kclim_ref"], sh["Km_clim"], 0.2, temp,
                                ea_clim=sh["Ea_clim"], c0_mode="qss")
        new = M.efflux(t, M.AC["theta25"], M.AC["kclim25"], sh["Ea_clim"], 0.2, temp, kdiff25=M.AC["kdiff25"])
        assert np.allclose(ref, new, rtol=1e-6, atol=1e-12), temp


def test_state_restart_matches():
    th, kc, ea = M.AC["theta25"], M.AC["kclim25"], 59000.0
    full = M.efflux(np.array([3.0, 5.0, 8.0]), th, kc, ea, 0.2, 20.0)
    f, c = M.state_at(3.0, th, kc, ea, 0.2, 20.0)
    rest = M.efflux_from_state(np.array([0.0, 2.0, 5.0]), f, c, th, kc, ea, 20.0)
    assert np.allclose(full, rest, rtol=1e-4)


def test_fstar_defined_and_kdiff25():
    assert abs(M.AC["kdiff25"] - 15.0) < 1e-6
    fs = M.fstar(25.0, M.AC["theta25"], M.AC["kclim25"], 59000.0, kdiff25=M.AC["kdiff25"])
    assert 0 < fs < 0.5


if __name__ == "__main__":
    test_parity_with_ailsa_craig(); test_state_restart_matches(); test_fstar_defined_and_kdiff25()
    print("model parity tests passed")
