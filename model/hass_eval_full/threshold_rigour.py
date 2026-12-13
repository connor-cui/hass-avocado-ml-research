"""Rigour checks for the ethylene-loop threshold of the frozen Hass mechanism. AI-written (Claude), 13 Dec 2026.
Model-only analysis of the published equations (no fruit data used); POST HOC with respect to the storage results.
  python threshold_rigour.py -> results/threshold_rigour.json

1. The gas-free states (gas = 0, any ripening fraction r) are equilibria of mechanism.rhs. Their transverse eigenvalue
   is lambda(T, r) = Vmax k_clim(T) r (1 - r) / 0.016 - k_diff(T); the starting gas is ~1e-4 of the 0.016 constant, so
   this linearisation is the exact local behaviour. Check: leading eigenvalue of a finite-difference Jacobian of the
   full 8-state system at the initial state against the closed form.
2. T*(r) at the start state (r = 0.24) and at maximum loop gain (r = 0.5).
3. Probability over parameter draws (Table 2 marginals, frozen draw rule) that stored fruit lose ethylene, by T.
4. Variance-based (Sobol, Saltelli/Jansen estimators) sensitivity of log loop gain at 2 C and 10 C and of the
   probability statement's driver, over the five loop parameters.
5. Ea_diff that would remove the threshold from the 0-12 C storage range (other parameters central).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diag_threshold as D  # noqa: E402

M, FP = D.M, D.FP
K_GAS = 0.016
LOOP = ("Vmax", "kdiff", "kclim", "Eadiff", "Eaclim")


def arr(k, ea, T):
    return k * math.exp(ea * (1 / M.REFERENCE_K - 1 / (T + 273.15)) / M.GAS_CONSTANT)


def rates(T, p=D.CP, E=D.CE):
    return tuple(arr(k, e, T) for k, e in zip(p[1:], E))


def jacobian_leading(T):
    r = rates(T)
    y0 = np.array(M.initial_state(r[0]), float)
    f = lambda y: np.array(M.rhs(y, 0.0, D.CP[0], r), float)
    J = np.zeros((8, 8))
    for j in range(8):
        h = 1e-7 * max(abs(y0[j]), 1e-9)
        e = np.zeros(8); e[j] = h
        J[:, j] = (f(y0 + e) - f(y0 - e)) / (2 * h)
    ev, vec = np.linalg.eig(J)
    gas_mode = int(np.argmax(np.abs(vec[0, :]) / np.linalg.norm(vec, axis=0)))
    return float(ev[gas_mode].real), D.lam(T), sorted(float(x) for x in ev.real)


def t_star_r(r, p=D.CP, E=D.CE):
    return D.t_star(p, E, r0=r)


def sample(u):
    """Map uniforms (n, 5) to loop parameters with the frozen rule max(N(mu, sd), 0.05 mu)."""
    cols = []
    for j, k in enumerate(LOOP):
        mu, sd = FP.TABLE2[k]
        cols.append(np.maximum(mu + sd * norm.ppf(np.clip(u[:, j], 1e-12, 1 - 1e-12)), 0.05 * mu))
    return np.column_stack(cols)


def log_gain(X, T, r=D.R0):
    inv = 1 / M.REFERENCE_K - 1 / (T + 273.15)
    V, kd, kc, Ed, Ec = X.T
    return np.log(V * kc * r * (1 - r) / K_GAS) - np.log(kd) + (Ec - Ed) * inv / M.GAS_CONSTANT


def sobol(fun, n, rng):
    d = len(LOOP)
    A, B = rng.random((n, d)), rng.random((n, d))
    fA, fB = fun(sample(A)), fun(sample(B))
    var = np.var(np.concatenate([fA, fB]))
    S1, ST = {}, {}
    for j, k in enumerate(LOOP):
        AB = A.copy(); AB[:, j] = B[:, j]
        fAB = fun(sample(AB))
        S1[k] = float(np.mean(fB * (fAB - fA)) / var)           # Saltelli 2010
        ST[k] = float(0.5 * np.mean((fA - fAB) ** 2) / var)      # Jansen 1999
    return S1, ST


def main():
    out = {"label": "POST HOC model-only analysis of the published equations; no fruit data used; not a test."}
    out["eigen_check"] = {f"{T}": dict(zip(("jacobian_gas_mode", "closed_form", "spectrum"), jacobian_leading(T))) for T in (0, 2, 4, 6, 10, 20)}
    out["T_star_r"] = {"r=0.24 (start)": t_star_r(0.24), "r=0.5 (max gain)": t_star_r(0.5)}
    out["T_star_by_r"] = {f"{r:.2f}": t_star_r(r) for r in (0.05, 0.1, 0.15, 0.2, 0.24, 0.3, 0.35, 0.4, 0.45, 0.5)}
    rng = np.random.default_rng(20261213)
    X = sample(rng.random((200000, 5)))
    out["P_lose_ethylene_by_T"] = {f"{T}": float(np.mean(log_gain(X, T) < 0)) for T in (-1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20)}
    out["P_Ec_le_Ed"] = float(np.mean(X[:, 4] <= X[:, 3]))
    out["sobol"] = {}
    for T in (2, 10):
        S1, ST = sobol(lambda Z: log_gain(Z, T), 2 ** 16, rng)
        out["sobol"][f"log_gain_{T}C"] = {"S1": S1, "ST": ST}
    S1, ST = sobol(lambda Z: log_gain(Z, 10) - log_gain(Z, 2), 2 ** 16, rng)
    out["sobol"]["gain_ratio_10C_vs_2C"] = {"S1": S1, "ST": ST}
    a = D.CP[0] * D.CP[2] * D.R0 * (1 - D.R0) / K_GAS
    G_ref = a / D.CP[1]
    need = {}
    for target in (-1.0, 0.0, 12.0):
        inv = 1 / M.REFERENCE_K - 1 / (target + 273.15)
        need[f"T*={target}C"] = D.CE[1] + math.log(G_ref) * M.GAS_CONSTANT / inv if inv != 0 else None
    out["Ea_diff_for_T_star"] = need
    out["G_at_Tref_central"] = G_ref
    out["note"] = ("Ea_diff_for_T_star gives the diffusion activation energy (J/mol, other parameters central) that "
                   "would put T* at that temperature. With Ea_diff = Ea_clim the gain no longer changes with T.")
    (HERE / "results" / "threshold_rigour.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
