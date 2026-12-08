"""Numerical identifiability and feature reparameterisation of the 4-lab primary fit (2026-12-08; logged before running).

AI-written code (Claude). Reads the saved fit (fit_qss_k15_lw_x4) and its lab bootstrap
(bootstrap_qss_k15_lw_x4_labs.csv); nothing is refitted and test A is not read.
  1. Eigen-decomposition of the column-normalised data Jacobian (all free parameters) at the best fit
     (finite differences, step 1e-4, data rows only, as evaluate_ac.ident): eigenvalues, condition number,
     loadings of the two sloppiest directions.
  2. Smallest eigenvalue and condition number at each bootstrap shared-parameter set (f0, scales at best fit).
  3. Cold-forecast curve features at the median fitted gap: time to peak and peak efflux at 20 and 25 C,
     take-off threshold f* at 25 C, theta = kdiff Km/Vmax at 25 C; spread over the bootstrap (97.5 / 2.5 %
     percentile ratio) beside the spread of Vmax, kclim_ref and Km_clim.
Outputs: results/ailsa_craig_fit/identifiability_features_x4_{spectrum,sloppy,features}.csv
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import os
from pathlib import Path

os.environ.setdefault("AC_DEV_SET", "screened_x4_20261205")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import simulate_ac as S  # noqa: E402

TAG = "qss_k15_lw_x4"
OUT = ROOT / "results" / "ailsa_craig_fit"
GRID = np.arange(0.0, 30.0001, 0.02)


def jacobian(p, x, eps=1e-4):
    n = sum(len(s["t"]) for s in p.series)
    base = p.residuals(x)[:n]
    J = np.empty((n, len(x)))
    for j in range(len(x)):
        xp = x.copy(); xp[j] += eps
        J[:, j] = (p.residuals(xp)[:n] - base) / eps
    nr = np.linalg.norm(J, axis=0)
    return J / np.where(nr > 0, nr, 1.0)


def names(p):
    return [f"log {n}" for n in p.free_shared] + [f"logit f0 {s['id']}" for s in p.series] + \
        [f"log scale {lab}" for lab in p.labs]


def features(p, shared, gap):
    out = {}
    for T in (20.0, 25.0):
        f0 = E.cold_f0(p, shared, T, gap)
        y = S.simulate_efflux(GRID, shared["Vmax"], shared["kdiff_ref"], shared["kclim_ref"], shared["Km_clim"], f0, T,
                              c0_mode="qss")
        i = int(np.argmax(y))
        out[f"Time to peak {T:.0f} C (d)"] = float(GRID[i])
        out[f"Peak efflux {T:.0f} C (uL/kg/h)"] = float(y[i])
    tk = 298.15
    kd, kc = S.arrhenius(shared["kdiff_ref"], S.EA_DIFF, tk), S.arrhenius(shared["kclim_ref"], shared["Ea_clim"], tk)
    out["Take-off threshold f* 25 C"] = S.take_off_threshold(shared["Vmax"], kd, kc, shared["Km_clim"])
    out["theta 25 C"] = kd * shared["Km_clim"] / shared["Vmax"]
    return out


def main():
    p, x = E.prob_from_fit(TAG)
    shared, f0, _ = p.unpack(x)
    nm = names(p)
    Jn = jacobian(p, x)
    ev, vec = np.linalg.eigh(Jn.T @ Jn)
    spec = pd.DataFrame({"Rank (1 = sloppiest)": np.arange(1, len(ev) + 1), "Eigenvalue": ev})
    spec["Condition number (max/this)"] = ev.max() / np.maximum(ev, 1e-300)
    spec.to_csv(OUT / "identifiability_features_x4_spectrum.csv", index=False)
    slop = pd.DataFrame({"Parameter": nm, "Sloppiest direction loading": vec[:, 0], "2nd sloppiest loading": vec[:, 1]})
    slop.to_csv(OUT / "identifiability_features_x4_sloppy.csv", index=False)
    print("eigenvalues:", np.round(ev, 5).tolist())
    print(f"condition number {ev.max() / ev.min():.3g}; excluding the structural zero direction "
          f"{ev.max() / ev[1]:.3g}")
    # Critique A (12-08): the zero direction is an exact symmetry (C, Vmax, Km_clim x lambda; lab scales / lambda);
    # check it directly on the data rows and on the penalised objective.
    n = sum(len(s_["t"]) for s_ in p.series)
    k = len(p.free_shared)
    for lam in (1.5, 3.0):
        xs = x.copy()
        xs[p.free_shared.index("Vmax")] += np.log(lam)
        xs[p.free_shared.index("Km_clim")] += np.log(lam)
        xs[k + p.ns:] -= np.log(lam)
        print(f"scale symmetry x{lam}: data SSR {np.sum(p.residuals(x)[:n] ** 2):.6f} -> "
              f"{np.sum(p.residuals(xs)[:n] ** 2):.6f}; full objective {np.sum(p.residuals(x) ** 2):.3f} -> "
              f"{np.sum(p.residuals(xs) ** 2):.3f}")
    print(slop.reindex(slop["Sloppiest direction loading"].abs().sort_values(ascending=False).index).head(8)
          .round(3).to_string(index=False))

    gaps = [E.gap_of(p, shared, s["temp"], f0[i]) for i, s in enumerate(p.series)]
    gap = float(np.median(gaps))
    boot = pd.read_csv(OUT / f"bootstrap_{TAG}_labs.csv")
    k = len(p.free_shared)
    rows, mins = [], []
    for _, r in boot.iterrows():
        sh = dict(shared, **{n: float(r[n]) for n in p.free_shared})
        xb = x.copy()
        xb[:k] = np.log([sh[n] for n in p.free_shared])
        Jb = jacobian(p, xb)                     # critique A (12-08): one Jacobian per resample
        e = np.linalg.eigvalsh(Jb.T @ Jb)
        mins.append((e[1], e.max() / e[1]))       # e[0] is the structural zero (scale symmetry); report the next
        rows.append({**{n: sh[n] for n in p.free_shared}, **features(p, sh, gap)})
    best = {**{n: shared[n] for n in p.free_shared}, **features(p, shared, gap)}
    b = pd.DataFrame(rows)
    feat = []
    for c in b.columns:
        lo, hi = np.nanpercentile(b[c], [2.5, 97.5])
        feat.append({"Quantity": c, "Kind": ("raw parameter" if c in p.free_shared else
                                             "parameter combination" if c.startswith("theta") else "curve feature"),
                     "Best fit": best[c], "Bootstrap 2.5 %": lo, "Bootstrap 97.5 %": hi,
                     "Spread ratio 97.5/2.5": hi / lo if lo > 0 else np.nan})
    fdf = pd.DataFrame(feat)
    fdf["Median gap used"] = gap
    fdf["Bootstrap 2nd-smallest eigenvalue range"] = f"{min(m[0] for m in mins):.2e}-{max(m[0] for m in mins):.2e}"
    fdf["Bootstrap condition number range (excl. structural zero)"] = f"{min(m[1] for m in mins):.3g}-{max(m[1] for m in mins):.3g}"
    fdf.to_csv(OUT / "identifiability_features_x4_features.csv", index=False)
    with pd.option_context("display.width", 220):
        print(fdf.drop(columns=["Median gap used"]).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
