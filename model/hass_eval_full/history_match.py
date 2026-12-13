"""History matching of the published Hass mechanism to the storage pattern of the development database.
AI-written (Claude), 13 Dec 2026. POST HOC and DEVELOPMENT only (every row was already scored; the band targets were
chosen after seeing the storage errors). Not a test. Question: is there ANY parameter set within +/-3 published SDs
(Table 2) for which the unchanged equations reproduce the observed storage effect in every storage-temperature band?

Design: scrambled Sobol sample over 7 storage-relevant parameters (Vmax, k_diff, k_clim, k_Esoft and the three
matching activation energies), each uniform on mean +/- 3 SD, floored at 5 % of the mean; hue terms at Table 2 means.
For each point, every database condition (55) is simulated and each non-reference row's within-block contrast
(log days to firmness < 15 N, 120 d cap, 0.5 d floor) is computed against its block reference, exactly as scored.
Targets: source-weighted mean contrast in four storage bands (<=2.5, 3-5, 5.5-7.5, 8-12 C).
Numerics: gas absolute tolerance 1e-22 and gas floored at 0 (cold storage drives gas below the frozen tolerance).
Implausibility I_b = |obs_b - model_b| / sqrt(V_obs,b + V_disc), with V_obs,b = between-source variance of source
means / n_sources (Vernon et al. 2010; Andrianakis et al. 2015). Report: share of points with max_b I_b < 3 (and the
second-largest < 3) for discrepancy SDs 0-0.5, the smallest discrepancy at which any point survives, and what the
survivors look like (e.g. whether production Ea <= loss Ea). Secondary: climacteric-peak rows with the efflux peak.
  python history_match.py [--n 2048] [--workers 3] -> results/history_match.json (+ history_match_points.npz)
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import warnings
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.stats import qmc

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import explore_fixes as X  # noqa: E402

M, FP = X.M, X.FP
NAMES = ("Vmax", "kdiff", "kclim", "kEsoft", "Eadiff", "Eaclim", "EaEsoft")
TGRID = np.arange(0.02, 120.0, 0.05)
ATOL = np.array(M.STATE_ATOL, float); ATOL[0] = 1e-22


def rhs(z, cap, r):
    z = list(z); z[0] = max(z[0], 0.0)
    return M.rhs(z, 0.0, cap, r)


BANDS = (("<=2.5", -9, 2.5), ("3-5", 2.5, 5.0), ("5.5-7.5", 5.0, 7.5), ("8-12", 7.5, 12.5))


def band_of(sT):
    for name, lo, hi in BANDS:
        if lo < sT <= hi:
            return name
    return None


def sim(cond, th):
    sT, sd, rT = cond
    p = (th["Vmax"], th["kdiff"], th["kclim"], th["kEsoft"], FP.TABLE2["kEHue"][0])
    E = (th["Eadiff"], th["Eaclim"], th["EaEsoft"], FP.TABLE2["EaEHue"][0])
    def rates(T):
        inv = 1 / M.REFERENCE_K - 1 / (T + 273.15)
        return tuple(k * math.exp(e * inv / M.GAS_CONSTANT) for k, e in zip(p[1:], E))
    T0 = rT if sT is None else sT
    y = list(M.initial_state(rates(T0)[0]))
    if sT is not None and sd > 0:
        r1 = rates(sT)
        s = solve_ivp(lambda t, z: rhs(z, p[0], r1), (0, sd), y, method="LSODA", rtol=1e-6, atol=ATOL, max_step=0.5)
        y = list(s.y[:, -1])
    r2 = rates(rT)
    s = solve_ivp(lambda t, z: rhs(z, p[0], r2), (0, TGRID[-1]), y, method="LSODA", t_eval=TGRID, rtol=1e-6,
                  atol=ATOL, max_step=0.5)
    st = s.y
    if st.shape[1] < len(TGRID):
        return math.nan, math.nan
    firm = 0.02 if st[4][0] <= 15 else (float(TGRID[np.argmax(st[4] <= 15)]) if st[4][-1] <= 15 else 120.0)
    peak = float(TGRID[int(np.argmax(st[0]))])
    return firm, peak


def job(args):
    i, th, conds = args
    return i, [sim(c, th) for c in conds]


def load():
    rows = list(csv.DictReader(open(HERE / "results" / "rows.csv", encoding="utf-8")))
    for r in rows:
        r["sT"] = None if r["sT"] in ("", "None") else float(r["sT"]); r["sd"] = float(r["sd"]); r["rT"] = float(r["rT"])
        r["y"] = float(r["y"]); r["is_ref"] = r["is_ref"] == "True"
    return rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=2048); ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    rows = load()
    conds = sorted({(r["sT"], r["sd"], r["rT"]) for r in rows}, key=str)
    ci = {c: i for i, c in enumerate(conds)}
    blocks = defaultdict(list)
    for r in rows:
        blocks[r["block"]].append(r)
    pairs = []                                         # (source, band, fam, obs contrast, cond idx, ref cond idx)
    for b, B in blocks.items():
        ref = next(r for r in B if r["is_ref"])
        for r in B:
            if r["is_ref"] or r["sT"] is None or band_of(r["sT"]) is None:
                continue
            pairs.append((r["source"], band_of(r["sT"]), r["fam"], r["y"] - ref["y"],
                          ci[(r["sT"], r["sd"], r["rT"])], ci[(ref["sT"], ref["sd"], ref["rT"])]))
    def band_stats(vals):
        bysrc = defaultdict(list)
        for s, v in vals:
            bysrc[s].append(v)
        m = np.array([np.mean(v) for v in bysrc.values()])
        return float(m.mean()), (float(m.var(ddof=1) / len(m)) if len(m) > 1 else float("nan")), len(m)
    obs = {bn: band_stats([(s, o) for s, b, f, o, _, _ in pairs if b == bn]) for bn, _, _ in BANDS}
    lo = np.array([max(FP.TABLE2[k][0] - 3 * FP.TABLE2[k][1], 0.05 * FP.TABLE2[k][0]) for k in NAMES])
    hi = np.array([FP.TABLE2[k][0] + 3 * FP.TABLE2[k][1] for k in NAMES])
    U = qmc.Sobol(d=len(NAMES), scramble=True, seed=20261213).random(a.n)
    P = lo + U * (hi - lo)
    P = np.vstack([[FP.TABLE2[k][0] for k in NAMES], P])  # row 0 = published central values
    res = np.full((len(P), len(conds), 2), np.nan)
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for k, (i, out) in enumerate(ex.map(job, [(i, dict(zip(NAMES, P[i])), conds) for i in range(len(P))], chunksize=4)):
            res[i] = np.array(out)
            if k % 100 == 0:
                print(f"{k}/{len(P)}", flush=True)
    np.savez_compressed(HERE / "results" / "history_match_points.npz", P=P, res=res, names=np.array(NAMES))
    out = dict(label="POST HOC, DEVELOPMENT only; targets chosen after seeing the errors; not a test.",
               n_points=int(len(P) - 1), ranges={k: [float(l), float(h)] for k, l, h in zip(NAMES, lo, hi)},
               observed_bands={k: dict(mean=v[0], var_of_mean=v[1], n_sources=v[2]) for k, v in obs.items()})
    for use_peak in (False, True):
        tag = "peak_matched" if use_peak else "firm15"
        L = np.log(np.maximum(res[:, :, 0], X.FLOOR))
        if use_peak:
            Lp = np.log(np.maximum(res[:, :, 1], X.FLOOR))
        model_band = {}
        for bn, _, _ in BANDS:
            bysrc = defaultdict(list)
            for s, b, f, o, c, rc in pairs:
                if b != bn:
                    continue
                LL = Lp if (use_peak and f == "climacteric_peak") else L
                bysrc[s].append(LL[:, c] - LL[:, rc])
            model_band[bn] = np.mean([np.mean(v, axis=0) for v in bysrc.values()], axis=0)
        sweep = {}
        I_all = {}
        for disc in (0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5):
            I = np.column_stack([np.abs(obs[bn][0] - model_band[bn]) / math.sqrt(obs[bn][1] + disc ** 2) for bn, _, _ in BANDS])
            I_all[disc] = I
            mx = np.nanmax(I[1:], axis=1); second = np.sort(I[1:], axis=1)[:, -2]
            sweep[f"{disc}"] = dict(share_max_lt3=float(np.mean(mx < 3)), share_second_lt3=float(np.mean(second < 3)),
                                    central_I=[float(x) for x in I[0]], min_max_I=float(np.nanmin(mx)))
        mxI = {d: np.nanmax(I[1:], axis=1) for d, I in I_all.items()}
        need = None
        for d in np.arange(0, 1.501, 0.01):
            I = np.column_stack([np.abs(obs[bn][0] - model_band[bn]) / math.sqrt(obs[bn][1] + d ** 2) for bn, _, _ in BANDS])
            if np.nanmin(np.nanmax(I[1:], axis=1)) < 3:
                need = float(d); break
        best = int(np.nanargmin(mxI[0.2])) + 1
        surv = np.nanmax(I_all[0.2][1:], axis=1) < 3
        out[tag] = dict(sweep=sweep, smallest_discrepancy_sd_with_any_survivor=need,
                        central_model_bands={bn: float(model_band[bn][0]) for bn, _, _ in BANDS},
                        best_point_at_disc_0_2=dict(params=dict(zip(NAMES, map(float, P[best]))),
                                                    bands={bn: float(model_band[bn][best]) for bn, _, _ in BANDS}),
                        survivors_at_disc_0_2=dict(n=int(surv.sum()),
                                                   share_Eaclim_le_Eadiff=float(np.mean(P[1:][surv, 5] <= P[1:][surv, 4])) if surv.any() else None,
                                                   param_medians={k: float(np.median(P[1:][surv, j])) for j, k in enumerate(NAMES)} if surv.any() else None),
                        model_band_range={bn: [float(np.nanmin(model_band[bn][1:])), float(np.nanmax(model_band[bn][1:]))] for bn, _, _ in BANDS})
        print(tag, json.dumps({k: out[tag][k] for k in ("smallest_discrepancy_sd_with_any_survivor", "central_model_bands", "model_band_range")}), flush=True)
    print("observed", out["observed_bands"])
    (HERE / "results" / "history_match.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
