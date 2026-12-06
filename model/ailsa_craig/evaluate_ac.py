"""Stage 3 evaluation: identifiability, profile likelihood and leave-one-lab-out validation.

Modes
  ident     collinearity indices of the shared parameters at the best fit (Brun et al. 2001)
  profile   profile likelihood for each shared parameter (all other parameters re-optimised)
  lolo      leave-one-lab-out: refit on 7 labs, warm/cold-start predictions of the held-out lab,
            compared with a naive baseline and the empirical shift-and-scale template
Results go to results/ailsa_craig_fit/.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
import itertools
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.special import expit, logit
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402

OUT = F.OUT
C = F.C_LOG

# Start-stage groups (harvest maturity) used for cold-start predictions.
STAGE = {"YOK09-F5-WT-no1MCP": "MG", "SAL07-F2A-WT": "MG", "GAM20-F2A-MG": "MG", "MA16-F1-MG1": "MG",
         "LI20-F2B-AIR": "MG", "WU26-F2B-CON": "MG", "CAN09-T1-MGH": "MG",
         "MA16-AF1-MG2": "lateMG", "MA16-AF1-MG3": "lateMG",
         "GAM20-F2B-BR": "BR+", "GAM20-F2C-EO": "BR+", "ITO21-F3C-WT": "BR+", "CAN09-T1-RRH": "BR+",
         # Bug fix 3 (2026-12-02): CHY24-30H's time origin is breaker (~4 d after its MG harvest), so it
         # belongs to the breaker-start group. Audit of all others: stage label matches the time origin.
         "BAR12-F4B-AC": "MG", "CHY24-F1F-30H": "BR+", "GAR24-F4B-C": "BR+", "WAN14-F5B-AC": "BR+"}


def has_threshold(shared):
    """True when the model has a hard take-off threshold (no constant production term)."""
    return not (shared.get("p_ripe", 0.0) > 0 or shared.get("p_basal", 0.0) > 0)


def f_star(prob, shared, temp_c, ref=False):
    """Take-off threshold f*(T) for the fitted shared parameters at temperature temp_c (P = 0).
    Critique fix (2026-12-04, reviewer B): with constant production (p_ripe > 0 or p_basal > 0) there is no
    hard threshold (every f0 > 0 ripens eventually; see tests), so nan is returned and callers use the
    no-threshold branch (f0 parameterised directly on the logit scale).
    Fix 2026-12-06 (code audit item 1): ref=True returns the P = 0 threshold f*_0(T) of the same kinetics even
    when production terms are present. It is the temperature-dependent REFERENCE for pooling f0 across
    temperatures (bug fix 1); without it the ripe and basal variants pooled raw logit f0 across 20 and 25 C."""
    from model.ailsa_craig.simulate_ac import arrhenius, EA_DIFF, take_off_threshold
    if not ref and not has_threshold(shared):
        return float("nan")
    tk = temp_c + 273.15
    kd = arrhenius(shared["kdiff_ref"], EA_DIFF, tk)
    kc = arrhenius(shared["kclim_ref"], shared.get("Ea_clim", F.EA_CLIM_DEFAULT), tk)
    return take_off_threshold(shared["Vmax"], kd, kc, shared["Km_clim"], shared.get("b_tail", 1.0))


def _logit_floor(prob, shared, temp_c, eps=0.02):
    fs = f_star(prob, shared, temp_c)
    return (logit(fs) + eps) if np.isfinite(fs) and 0 < fs < 1 else -8.0


_REF_TEMPS = None


def _ref_temps():
    """Temperatures of the development series (the pooling reference must be the same kind at all of them)."""
    global _REF_TEMPS
    if _REF_TEMPS is None:
        _REF_TEMPS = sorted({float(x["temp"]) for x in F.load_series(F.DEV_SERIES)})
    return _REF_TEMPS


def loop_gain(shared, temp_c):
    """g(T) = Vmax kclim(T) / (kdiff(T) Km): the P = 0 threshold exists iff g > 4 (b_tail = 1), and for small
    f*_0, f*_0 ~ 1/g, so -log g(T) is the small-threshold form of logit f*_0(T)."""
    from model.ailsa_craig.simulate_ac import arrhenius, EA_DIFF
    tk = temp_c + 273.15
    kd = arrhenius(shared["kdiff_ref"], EA_DIFF, tk)
    kc = arrhenius(shared["kclim_ref"], shared.get("Ea_clim", F.EA_CLIM_DEFAULT), tk)
    return float(shared["Vmax"] * kc / (kd * shared["Km_clim"]))


def ref_kind(shared, temp_c=None):
    """'threshold' if logit f*_0 is used, 'gain' if -log g(T) is used, 'none' (parent without a threshold)."""
    temps = set(_ref_temps()) | ({float(temp_c)} if temp_c is not None else set())
    valid = all(np.isfinite(f := f_star(None, shared, t, ref=True)) and 0 < f < 1 for t in temps)
    if valid:
        return "threshold"
    return "none" if has_threshold(shared) else "gain"


def logit_ref(prob, shared, temp_c):
    """(reference, valid threshold) for pooling f0 across temperatures.
    * P = 0 threshold f*_0(T) in (0, 1) at every development temperature: logit f*_0(T) (fix 1, 2026-12-06).
    * Parent (no production terms) without a valid threshold: 0, as before (such a fruit cannot ripen).
    * Production terms present and the P = 0 threshold missing at some development temperature: -log g(T)
      (second critique, reviewer A, 2026-12-06). Falling back to 0 there pooled raw logit f0 across 20 and 25 C
      again (the ripe GAM20 fold in both sets). The kind is chosen per parameter set, never per temperature, so
      one fold never mixes the two references."""
    kind = ref_kind(shared, temp_c)
    if kind == "threshold":
        return float(logit(f_star(prob, shared, temp_c, ref=True))), True
    if kind == "none":
        fs = f_star(prob, shared, temp_c, ref=True)
        ok = bool(np.isfinite(fs) and 0 < fs < 1)
        return (float(logit(fs)) if ok else 0.0), ok
    return float(-np.log(loop_gain(shared, temp_c))), False


def gap_of(prob, shared, temp_c, f0):
    """Pooling coordinate of a fitted f0: logit f0 - logit f*_0(T) (fix 2026-12-06: same reference in every branch)."""
    return float(logit(f0) - logit_ref(prob, shared, temp_c)[0])


def cold_f0(prob, shared, temp_c, gap, floor=0.05):
    """f0 for a pooled gap at the held-out temperature. The 0.05 floor applies only when a hard threshold exists
    (with production terms a sub-reference f0 still ripens, so negative gaps are kept)."""
    lf, ok = logit_ref(prob, shared, temp_c)
    g = max(gap, floor) if (ok and has_threshold(shared)) else gap
    return float(expit(lf + g))


def warm_gap_bounds(prob, shared, temp_c):
    """(reference logit, lower gap bound, upper gap bound) for warm starts on the gap scale. With a threshold the
    gap stays >= 0.02 (fix 5); without one f0 may go down to expit(-8)."""
    lf, ok = logit_ref(prob, shared, temp_c)
    g_lo = 0.02 if (ok and has_threshold(shared)) else -8.0 - lf
    return lf, g_lo, max(6.0 - lf, 0.1)


def load_best(tag="dev_full"):
    return np.array(json.loads((OUT / f"fit_{tag}_best_x.json").read_text()))


def problem_from_meta(series, meta):
    o = meta.get("options") or {"fixed": meta.get("fixed") or {}, "c0_mode": "phi0", "free_ea": False}
    # Protocol screen (2026-12-05): a fit made on another development set must not be re-evaluated on this one.
    if o.get("dev_set") != F.DEV_SET_ID:
        raise ValueError(f"fit options are for development set {o.get('dev_set')!r}, current is {F.DEV_SET_ID!r}; "
                         "refit under a new tag")
    return F.Problem(series, sigma=meta["sigma"], fixed=o["fixed"], c0_mode=o["c0_mode"], free_ea=o["free_ea"],
                     ext=o.get("ext"), weighting=o.get("weighting", "series"),
                     censor=o.get("censor", False))


def prob_from_fit(tag="dev_full"):
    meta = json.loads((OUT / f"fit_{tag}.json").read_text())
    return problem_from_meta(F.load_series(F.DEV_SERIES), meta), load_best(tag)


# ---------------------------------------------------------------------- identifiability
def ident(tag="dev_full"):
    p, x = prob_from_fit(tag)
    k = len(p.free_shared)
    n_data = sum(len(s["t"]) for s in p.series)
    eps = 1e-4
    base = p.residuals(x)[:n_data]
    S = np.empty((n_data, k))
    for j in range(k):
        xp = x.copy(); xp[j] += eps
        S[:, j] = (p.residuals(xp)[:n_data] - base) / eps
    Sn = S / np.linalg.norm(S, axis=0)
    rows = []
    for r in range(2, k + 1):
        for combo in itertools.combinations(range(k), r):
            ev = np.linalg.eigvalsh(Sn[:, combo].T @ Sn[:, combo])
            rows.append({"Parameters": " + ".join(p.free_shared[c] for c in combo),
                         "Collinearity index": round(float(1 / np.sqrt(max(ev.min(), 1e-300))), 2)})
    corr = np.corrcoef(S.T)
    out = pd.DataFrame(rows).sort_values("Collinearity index", ascending=False)
    out.to_csv(OUT / f"identifiability_{tag}_collinearity.csv", index=False)
    pd.DataFrame(corr, index=p.free_shared, columns=p.free_shared).round(3).to_csv(
        OUT / f"identifiability_{tag}_sensitivity_correlation.csv")
    print(out.to_string(index=False))
    print(pd.DataFrame(corr, index=p.free_shared, columns=p.free_shared).round(3))
    # Critique fix 21 (2026-12-04): collinearity on the full data Jacobian, including the lab log scales
    # (data rows only, so the sum-to-zero anchor and priors are excluded on purpose: this shows what the
    # data alone can separate).
    ncol = len(x)
    Sf = np.empty((n_data, ncol))
    for j in range(ncol):
        xp = x.copy(); xp[j] += eps
        Sf[:, j] = (p.residuals(xp)[:n_data] - base) / eps
    norms = np.linalg.norm(Sf, axis=0)
    Sfn = Sf / np.where(norms > 0, norms, 1.0)
    scale_cols = list(range(k + p.ns, ncol))
    full = []
    for r in range(1, k + 1):
        for combo in itertools.combinations(range(k), r):
            cols = list(combo) + scale_cols
            ev = np.linalg.eigvalsh(Sfn[:, cols].T @ Sfn[:, cols])
            full.append({"Parameters": " + ".join(p.free_shared[c] for c in combo) + " + all lab scales",
                         "Collinearity index": round(float(1 / np.sqrt(max(ev.min(), 1e-300))), 1)})
    fdf = pd.DataFrame(full).sort_values("Collinearity index", ascending=False)
    fdf.to_csv(OUT / f"identifiability_{tag}_collinearity_with_lab_scales.csv", index=False)
    print(fdf.to_string(index=False))
    shared, _, _ = p.unpack(x)
    der = derived(shared)
    pd.DataFrame([{"Quantity": k_, "Value": v} for k_, v in
                  {**{f"{n_} (given kdiff = 15 d-1 at 25 C)" if n_ == "Km_clim" else n_: shared[n_]
                      for n_ in p.free_shared}, **der}.items()]).to_csv(
        OUT / f"identifiability_{tag}_identified_quantities.csv", index=False)
    print(der)


# ---------------------------------------------------------------------- profile likelihood
def _fit_fixed(q, x0, n_extra=0, seed=0):
    lo, hi = q.bounds()
    cands = [np.clip(x0, lo + 1e-9, hi - 1e-9)]
    rng = np.random.default_rng(seed)
    for _ in range(n_extra):                       # multistart around a failed point
        cands.append(np.clip(x0 + rng.normal(0, 0.5, len(x0)), lo + 1e-9, hi - 1e-9))
    best = None
    for c in cands:
        r = least_squares(q.residuals, c, bounds=(lo, hi), method="trf", x_scale="jac", max_nfev=300,
                          jac_sparsity=q.jac_sparsity(), tr_solver="lsmr")
        if best is None or r.cost < best.cost:
            best = r
    return best


def _profile_side(args):
    """Bug fix 6 (2026-12-02): continuation outward from the optimum, each point warm-started from its
    neighbour; a point that is non-monotone (cost drops by > 0.05 or jumps by > 25) is retried with
    multistart. Stops once Delta cost > 4 or 30 steps."""
    tag, name, direction, step = args
    p, x = prob_from_fit(tag)
    j = p.free_shared.index(name)
    keep = [i for i, n in enumerate(p.free_shared) if n != name]
    k = len(p.free_shared)
    best_cost = float(0.5 * np.sum(p.residuals(x) ** 2))
    prev_x, prev_cost, out = np.r_[x[keep], x[k:]], best_cost, []
    for i in range(1, 31):
        val = float(np.exp(x[j] + direction * step * i))
        fixed = dict(p.fixed); fixed[name] = val
        q = F.Problem(p.series, sigma=p.sigma, fixed=fixed, c0_mode=p.c0_mode, free_ea=p.free_ea, ext=p.ext,
                      weighting=p.weighting, censor=p.censor)
        r = _fit_fixed(q, prev_x)
        retried = False
        if r.cost < prev_cost - 0.05 or r.cost > prev_cost + 25:
            r2 = _fit_fixed(q, prev_x, n_extra=4, seed=i)
            retried = True
            if r2.cost < r.cost:
                r = r2
        out.append({"Parameter": name, "Value": val, "Cost": float(r.cost), "Delta cost": float(r.cost - best_cost),
                    "Retried": retried})
        prev_x, prev_cost = r.x, r.cost
        if r.cost - best_cost > 4.0:
            break
    return out


def _crossing(g, best_val, side):
    """Interpolate where Delta cost crosses 1.92 (in log parameter), on one side of the optimum."""
    g = g.sort_values("Value", ascending=(side > 0))
    prev_v, prev_d = np.log(best_val), 0.0
    for _, r in g.iterrows():
        v, d = np.log(r["Value"]), r["Delta cost"]
        if d >= 1.92:
            return float(np.exp(prev_v + (1.92 - prev_d) * (v - prev_v) / (d - prev_d)))
        prev_v, prev_d = v, d
    return float("nan")                            # not bounded within the explored range


def derived(shared):
    """Estimable combinations: kclim at 25 C, Vmax/rho, theta = kdiff*Km/Vmax (25 C)."""
    from model.ailsa_craig.simulate_ac import arrhenius, EA_DIFF, RHO_TOMATO
    kc25 = arrhenius(shared["kclim_ref"], shared.get("Ea_clim", F.EA_CLIM_DEFAULT), 298.15)
    kd25 = arrhenius(shared["kdiff_ref"], EA_DIFF, 298.15)
    return {"kclim_25C": float(kc25), "Vmax_over_rho": float(shared["Vmax"] / RHO_TOMATO),
            "theta_25C": float(kd25 * shared["Km_clim"] / shared["Vmax"])}


def _boot_fit(args):
    tag, b, labs_draw = args
    meta = json.loads((OUT / f"fit_{tag}.json").read_text())
    series = F.load_series(F.DEV_SERIES)
    boot = []
    for k_, lab in enumerate(labs_draw):           # duplicated labs become distinct labs
        for s_ in series:
            if s_["lab"] == lab:
                c = dict(s_); c["lab"] = f"{lab}#{k_}"; c["id"] = f"{s_['id']}#{k_}"
                boot.append(c)
    q = problem_from_meta(boot, meta)
    x_best = load_best(tag)
    k = len(q.free_shared)
    cands = [np.r_[x_best[:k], np.full(q.ns, F.F0_PRIOR_MU), np.zeros(q.nl)]] + F.starts(q, 4, seed=1000 + b)
    best = min((F._one_start((q, x0, i)) for i, x0 in enumerate(cands)), key=lambda r: r["cost"])
    shared, _, _ = q.unpack(np.asarray(best["x"]))
    return {"Resample": b, **{k_: v for k_, v in shared.items()}, **derived(shared)}


def profile(workers, tag="dev_full", step=0.1, n_boot=30):
    p, x = prob_from_fit(tag)
    jobs = [(tag, name, d, step) for name in p.free_shared for d in (-1, 1)]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = pd.DataFrame([r for side in ex.map(_profile_side, jobs) for r in side])
    res.to_csv(OUT / f"profile_{tag}_likelihood.csv", index=False)
    shared_best, _, _ = p.unpack(x)
    summ = []
    for name, g in res.groupby("Parameter"):
        bv = shared_best[name]
        lo_ = _crossing(g[g["Value"] < bv], bv, -1)
        hi_ = _crossing(g[g["Value"] > bv], bv, +1)
        summ.append({"Parameter": name, "Best": bv, "95% profile CI low": lo_, "95% profile CI high": hi_,
                     "Lower bounded": bool(np.isfinite(lo_)), "Upper bounded": bool(np.isfinite(hi_)),
                     "Points retried": int(g["Retried"].sum())})
    s = pd.DataFrame(summ)
    s.to_csv(OUT / f"profile_{tag}_summary.csv", index=False)
    print(s.to_string(index=False))
    # Lab cluster bootstrap (planned in Stage 3, previously not run).
    labs = sorted({F.lab_of(i) for i in F.DEV_SERIES})
    rng = np.random.default_rng(31415)
    draws = [list(rng.choice(labs, size=len(labs), replace=True)) for _ in range(n_boot)]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        boots = pd.DataFrame(list(ex.map(_boot_fit, [(tag, b, d) for b, d in enumerate(draws)])))
    boots.to_csv(OUT / f"bootstrap_{tag}_labs.csv", index=False)
    best_der = derived(shared_best)
    rows = []
    for col in ["Vmax", "kclim_ref", "Km_clim", "kclim_25C", "Vmax_over_rho", "theta_25C"]:
        best_val = shared_best.get(col, best_der.get(col))
        rows.append({"Quantity": col, "Best": best_val, "Bootstrap 2.5%": boots[col].quantile(0.025),
                     "Bootstrap 97.5%": boots[col].quantile(0.975), "Bootstrap median": boots[col].median()})
    bs = pd.DataFrame(rows)
    bs.to_csv(OUT / f"bootstrap_{tag}_summary.csv", index=False)
    print(bs.to_string(index=False))


# ---------------------------------------------------------------------- baselines
def template(t, mu, a, sr, sf, b):
    z = np.where(t < mu, (t - mu) / sr, (t - mu) / sf)
    return a * (b + (1 - b) * np.exp(-0.5 * z ** 2))


def fit_template(train, lab_weighted=False):
    """Shared shape (sr, sf, b) + per-series (mu, log a), on log(y + C), 25 C-equivalent days (Q10 2).
    lab_weighted (2026-12-06, code-audit item 7; default off = unchanged): each lab gets equal total weight,
    as in the lab-weighted mechanistic fit and the mean curve (used by stage5_fairwarm only)."""
    ser = [(s["t"] * 2 ** ((s["temp"] - 25) / 10), s["y"]) for s in train]
    n = len(ser)
    labs = [s["lab"] for s in train]
    wl = [1.0 / np.sqrt(labs.count(lab)) if lab_weighted else 1.0 for lab in labs]

    def res(q):
        sr, sf, b = np.exp(q[0]), np.exp(q[1]), expit(q[2])
        out = []
        for i, (t, y) in enumerate(ser):
            yh = template(t, q[3 + i], np.exp(q[3 + n + i]), sr, sf, b)
            out.append(wl[i] * (np.log(y + C) - np.log(yh + C)) / np.sqrt(len(t)))
        return np.concatenate(out)
    q0 = np.r_[np.log(2.0), np.log(4.0), logit(0.1), [t[np.argmax(y)] for t, y in ser],
               [np.log(max(y.max(), 0.1)) for _, y in ser]]
    r = least_squares(res, q0, method="trf")
    q = r.x
    return {"sr": np.exp(q[0]), "sf": np.exp(q[1]), "b": expit(q[2]),
            "mu": dict(zip([s["id"] for s in train], q[3:3 + n])),
            "loga": dict(zip([s["id"] for s in train], q[3 + n:]))}


# ---------------------------------------------------------------------- warm/cold predictions
def mech_warm(prob, shared, ser, k_fit=2):
    """Fit only f0 and the lab scale on the first k_fit points (with their priors); predict the rest."""
    t, y = ser["t"], ser["y"]
    yf = y[:k_fit]

    def res(q):
        try:
            yh = prob.predict(shared, float(expit(q[0])), q[1], ser, times=t[:k_fit])
        except (RuntimeError, ValueError):
            return np.full(k_fit + 2, 50.0)
        return np.r_[(np.log(yf + C) - np.log(yh + C)) / prob.sigma,
                     (q[0] - F.F0_PRIOR_MU) / F.F0_PRIOR_SD, q[1] / F.LAB_SD]
    # Bug fix 5 (2026-12-02): do not accept a sub-threshold f0 (the fruit would never ripen).
    lb = _logit_floor(prob, shared, ser["temp"])
    best = None
    for off in [0.05, 0.5, 1.5, 3.0]:
        r = least_squares(res, [min(lb + off, 5.9), 0.0], bounds=([lb, -3], [6, 3]))
        if best is None or r.cost < best.cost:
            best = r
    return prob.predict(shared, float(expit(best.x[0])), best.x[1], ser)


def mech_cold(prob, shared, gap_by_stage, ser):
    """Bug fix 1 (2026-12-02): pool the distance above the take-off threshold, not raw f0.
    f0 = expit(logit f*(T_held) + median gap for the stage), with the gap kept >= 0.05 (above f*)."""
    gap = gap_by_stage.get(STAGE.get(ser["id"]), gap_by_stage["all"])
    return prob.predict(shared, cold_f0(prob, shared, ser["temp"], gap), 0.0, ser)


def templ_warm(tp, ser, k_fit=2, sd_mult=1.0):
    t = ser["t"] * 2 ** ((ser["temp"] - 25) / 10)
    y = ser["y"]
    mu0 = np.median(list(tp["mu"].values())); a0 = np.median(list(tp["loga"].values()))

    def res(q):
        yh = template(t[:k_fit], q[0], np.exp(q[1]), tp["sr"], tp["sf"], tp["b"])
        return np.r_[(np.log(y[:k_fit] + C) - np.log(yh + C)) / 0.3, (q[0] - mu0) / (5.0 * sd_mult),
                     (q[1] - a0) / (1.0 * sd_mult)]
    r = least_squares(res, [mu0, a0])
    return template(t, r.x[0], np.exp(r.x[1]), tp["sr"], tp["sf"], tp["b"])


def templ_cold(tp, ser, train_ids):
    t = ser["t"] * 2 ** ((ser["temp"] - 25) / 10)
    grp = [i for i in train_ids if STAGE.get(i) == STAGE.get(ser["id"])] or train_ids
    mu = np.median([tp["mu"][i] for i in grp]); a = np.median([tp["loga"][i] for i in grp])
    return template(t, mu, np.exp(a), tp["sr"], tp["sf"], tp["b"])


# ---------------------------------------------------------------------- fixes 15 and 16 (2026-12-04)
def gap_groups(train, gaps):
    """Training-fold gaps (logit f0 - logit f*(T)) per start-stage group, with lab-equal weights.
    A group is used only with >= 3 training series from >= 2 labs; otherwise "all" is used."""
    out = {}
    for g in ["all", "MG", "lateMG", "BR+"]:
        idx = [i for i, s in enumerate(train) if g == "all" or STAGE.get(s["id"]) == g]
        labs = [train[i]["lab"] for i in idx]
        if len(idx) < 3 or len(set(labs)) < 2:
            continue
        w = np.array([1.0 / labs.count(lab) for lab in labs])
        out[g] = (np.array([gaps[i] for i in idx]), w / w.sum())
    return out


def pick_group(groups, sid):
    return groups.get(STAGE.get(sid), groups["all"])


def weighted_mean_sd(v, w, floor=0.5):
    m = float(np.sum(w * v))
    return m, float(max(floor, np.sqrt(np.sum(w * (v - m) ** 2))))


def mech_warm_emp(prob, shared, ser, mu, sd, k_fit=2, sd_mult=1.0):
    """Fix 15: warm start with an empirical prior. f0 is parameterised as its gap above the take-off
    threshold at the series' temperature; the gap prior N(mu, sd) comes from the training fold (by stage,
    lab-weighted). The gap stays >= 0.02 (fix 5). The lab-scale prior is unchanged. sd_mult scales
    both prior SDs (sensitivity x0.5 / x2)."""
    t, y = ser["t"], ser["y"]
    yf = y[:k_fit]
    # Critique fix (2026-12-04): with no threshold the gap may be negative (the old 0.02 bound forced f0 >= 0.5).
    # Fix 2026-12-06: the gap is measured from the P = 0 reference f*_0(T) in every branch, as in the fold gaps.
    lf, g_lo, g_hi = warm_gap_bounds(prob, shared, ser["temp"])

    def res(q):
        try:
            yh = prob.predict(shared, float(expit(lf + q[0])), q[1], ser, times=t[:k_fit])
        except (RuntimeError, ValueError):
            return np.full(k_fit + 2, 50.0)
        return np.r_[(np.log(yf + C) - np.log(yh + C)) / prob.sigma,
                     (q[0] - mu) / (sd * sd_mult), q[1] / (F.LAB_SD * sd_mult)]
    best = None
    for g0 in sorted({0.05, mu, mu + 1.0, mu + 2.5}):
        g0 = float(np.clip(g0, g_lo + 0.01, g_hi - 0.01))
        r = least_squares(res, [g0, 0.0], bounds=([g_lo, -3], [g_hi, 3]))
        if best is None or r.cost < best.cost:
            best = r
    return prob.predict(shared, float(expit(lf + best.x[0])), best.x[1], ser)


def mech_cold_components(prob, shared, gv, ser, times=None):
    """Fix 16: one cold prediction per training gap in the series' stage group (gap kept >= 0.05)."""
    out = []
    for g in gv:
        out.append(prob.predict(shared, cold_f0(prob, shared, ser["temp"], g), 0.0, ser, times=times))
    return np.array(out)                          # (n_gaps, n_times)


def _A(m, s):
    z = m / s
    return 2 * s * norm.pdf(z) + m * (2 * norm.cdf(z) - 1)


def crps_pit(z, mus, sds, w):
    """CRPS and PIT of observation z under a Gaussian mixture (log scale; Grimit et al. 2006 form)."""
    mus, sds, w = np.atleast_1d(mus), np.atleast_1d(sds), np.atleast_1d(w)
    t1 = np.sum(w * _A(z - mus, sds))
    dm = mus[:, None] - mus[None, :]
    ds = np.sqrt(sds[:, None] ** 2 + sds[None, :] ** 2)
    t2 = 0.5 * np.sum(w[:, None] * w[None, :] * _A(dm, ds))
    return float(t1 - t2), float(np.sum(w * norm.cdf((z - mus) / sds)))


def labw_rms(train, preds):
    """Lab-weighted RMS of log errors: series MSE -> lab mean -> mean over labs -> sqrt."""
    per = {}
    for s, yh in zip(train, preds):
        per.setdefault(s["lab"], []).append(np.mean((np.log(s["y"] + C) - np.log(np.clip(yh, 0, None) + C)) ** 2))
    return float(np.sqrt(np.mean([np.mean(v) for v in per.values()])))


def peak_metrics(ser, f_dense, tt):
    """Peak-day error in 25 C-equivalent days and log peak-height ratio (observed peak from the data)."""
    y = ser["y"]
    j = int(np.argmax(y))
    yd = f_dense(tt)
    tp = float(tt[int(np.argmax(yd))])
    q = 2 ** ((ser["temp"] - 25) / 10)
    return {"Obs peak interior": bool(0 < j < len(y) - 1),
            "Peak-day error (t25 d)": (tp - float(ser["t"][j])) * q,
            "Log peak ratio": float(np.log((yd.max() + C) / (y.max() + C)))}


def score(y, yh, start=0):
    y, yh = y[start:], yh[start:]
    if len(y) == 0:
        return np.nan, np.nan
    rmse = float(np.sqrt(np.mean((np.log(y + C) - np.log(yh + C)) ** 2)))
    m = y >= 0.5
    mape = float(np.mean(np.abs(y[m] - yh[m]) / y[m]) * 100) if m.any() else np.nan
    return rmse, mape


def _lolo_fold(args):
    held, starts_n, x_full, tag = args
    series = F.load_series(F.DEV_SERIES)
    train = [s for s in series if s["lab"] != held]
    test = [s for s in series if s["lab"] == held]
    meta = json.loads((OUT / f"fit_{tag}.json").read_text())
    prob = problem_from_meta(train, meta)
    prob.sigma = 0.3
    # Bug fix 8 (2026-12-02): fold-only starts (no full-data seed) and sigma re-estimated in the fold.
    seed = sum(map(ord, held)) * 7 + 11          # deterministic across processes (hash() is salted)
    cands = F.starts(prob, starts_n, seed=seed)
    best = min((F._one_start((prob, x0, i)) for i, x0 in enumerate(cands)), key=lambda r: r["cost"])
    for rnd in range(4):
        old = prob.sigma
        new = F.refine_sigma(prob, np.asarray(best["x"]))
        if abs(new - old) / old < 0.01:
            break
        cands = [np.asarray(best["x"])] + F.starts(prob, 4, seed=seed + 97 * (rnd + 1))
        best = min((F._one_start((prob, x0, i)) for i, x0 in enumerate(cands)), key=lambda r: r["cost"])
    shared, f0, s = prob.unpack(np.asarray(best["x"]))
    # Bug fix 1: per-stage median of logit(f0) - logit(f*(T)) at each training series' temperature.
    gaps = []
    for i, ser in enumerate(train):
        gaps.append(gap_of(prob, shared, ser["temp"], f0[i]))      # fix 2026-12-06: P = 0 reference in every branch
    f0_by = {"all": float(np.median(gaps))}
    for g in {"MG", "lateMG", "BR+"}:
        v = [gaps[i] for i, ser in enumerate(train) if STAGE.get(ser["id"]) == g]
        if v:
            f0_by[g] = float(np.median(v))
    groups = gap_groups(train, gaps)
    fold_f0 = {ser["id"]: {"f0": float(f0[i]), "gap": gaps[i], "temp": ser["temp"],
                           "f_star": f_star(prob, shared, ser["temp"], ref=True),
                           "Reference": ref_kind(shared, ser["temp"])} for i, ser in enumerate(train)}
    fold_scale = dict(zip(prob.labs, np.exp(s).tolist()))
    tp = fit_template(train)
    train_ids = [s_["id"] for s_ in train]
    pooled_v = np.concatenate([np.log(s_["y"] + C) for s_ in train])
    pooled = np.mean(pooled_v)
    # Predictive spreads on the log scale for CRPS / PIT (fix 16), all from the training fold only:
    # plug-in models use their own lab-weighted cold residual RMS on the training series; the f0 mixture
    # uses the fit sigma plus the between-lab scale variance (its f0 spread is explicit).
    sd_mech = labw_rms(train, [mech_cold(prob, shared, f0_by, s_) for s_ in train])
    sd_tmpl = labw_rms(train, [templ_cold(tp, s_, train_ids) for s_ in train])
    sd_naive = float(np.std(pooled_v))
    sd_mix = float(np.sqrt(prob.sigma ** 2 + np.mean(s ** 2)))
    rows, points = [], []
    for ser in test:
        y = ser["y"]
        n = len(y)
        z = np.log(y + C)
        gv, gw = pick_group(groups, ser["id"])
        mu_g, sd_g = weighted_mean_sd(gv, gw)
        comp = mech_cold_components(prob, shared, gv, ser)
        lcomp = np.log(np.clip(comp, 0, None) + C)
        pp = np.exp(gw @ lcomp) - C                 # posterior-predictive mean on the log scale
        tt = np.linspace(0, ser["t"].max() + 2.0, 300)
        templ_c = templ_cold(tp, ser, train_ids)
        mech_c = mech_cold(prob, shared, f0_by, ser)
        warm2 = n >= 3
        warm3 = n >= 4
        preds = {
            "Mechanistic": (mech_c,
                            mech_warm(prob, shared, ser) if warm2 else None,
                            mech_warm(prob, shared, ser, k_fit=3) if warm3 else None),
            "Mechanistic v2": (pp,
                               mech_warm_emp(prob, shared, ser, mu_g, sd_g) if warm2 else None,
                               mech_warm_emp(prob, shared, ser, mu_g, sd_g, k_fit=3) if warm3 else None),
            "Mechanistic v2 [prior SD x0.5]": (None,
                                               mech_warm_emp(prob, shared, ser, mu_g, sd_g, sd_mult=0.5)
                                               if warm2 else None, None),
            "Mechanistic v2 [prior SD x2]": (None,
                                             mech_warm_emp(prob, shared, ser, mu_g, sd_g, sd_mult=2.0)
                                             if warm2 else None, None),
            "Template (shift+scale)": (templ_c,
                                       templ_warm(tp, ser) if warm2 else None,
                                       templ_warm(tp, ser, k_fit=3) if warm3 else None),
            "Template [prior SD x0.5]": (None, templ_warm(tp, ser, sd_mult=0.5) if warm2 else None, None),
            "Template [prior SD x2]": (None, templ_warm(tp, ser, sd_mult=2.0) if warm2 else None, None),
            "Naive": (np.full(n, np.exp(pooled) - C),
                      np.full(n, np.mean(y[:2])) if warm2 else None,
                      np.full(n, np.mean(y[:3])) if warm3 else None)}
        dense = {"Mechanistic": lambda u: mech_cold(prob, shared, f0_by, {**ser, "t": u}),
                 "Mechanistic v2": lambda u: np.exp(gw @ np.log(np.clip(
                     mech_cold_components(prob, shared, gv, ser, times=u), 0, None) + C)) - C,
                 "Template (shift+scale)": lambda u: templ_cold(tp, {**ser, "t": u}, train_ids)}
        for model, (cold, warm, w3) in preds.items():
            rc, mc = score(y, cold) if cold is not None else (np.nan, np.nan)
            rw, mw = score(y, warm, start=2) if warm is not None else (np.nan, np.nan)
            r3, _ = score(y, w3, start=3) if w3 is not None else (np.nan, np.nan)
            row = {"Held-out lab": held, "Series": ser["id"], "Model": model,
                   "Cold log-RMSE": rc, "Cold MAPE %": mc, "Warm log-RMSE": rw, "Warm MAPE %": mw,
                   "Warm k=3 log-RMSE": r3, "Obs peak day": float(ser["t"][np.argmax(y)]),
                   "Cold pred peak day": float(ser["t"][np.argmax(cold)]) if cold is not None else np.nan}
            if model in dense:
                row.update(peak_metrics(ser, dense[model], tt))
            rows.append(row)
            for j in range(n):
                cr, pit = np.nan, np.nan
                if model == "Mechanistic v2":
                    cr, pit = crps_pit(z[j], lcomp[:, j], np.full(len(gw), sd_mix), gw)
                elif cold is not None:
                    sd_ = {"Mechanistic": sd_mech, "Template (shift+scale)": sd_tmpl, "Naive": sd_naive}[model]
                    cr, pit = crps_pit(z[j], np.log(max(cold[j], 0) + C), sd_, 1.0)
                points.append({"Held-out lab": held, "Series": ser["id"], "Model": model, "Index": j,
                               "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(y[j]),
                               "Cold pred": float(cold[j]) if cold is not None else np.nan,
                               "Warm pred": float(warm[j]) if warm is not None else np.nan,
                               "Warm3 pred": float(w3[j]) if w3 is not None else np.nan,
                               "Cold CRPS": cr, "Cold PIT": pit})
    return {"held": held, "rows": rows, "points": points, "shared": shared, "fold_cost": best["cost"],
            "sigma": prob.sigma, "fold_f0": fold_f0, "fold_scale": fold_scale, "gap_by_stage": f0_by,
            "pred_sd": {"mech": sd_mech, "template": sd_tmpl, "naive": sd_naive, "mixture": sd_mix}}


def lolo(workers, starts_n=12, tag="dev_full"):
    x_full = None                                # bug fix 8: folds no longer use the full-data optimum
    labs = sorted({F.lab_of(s) for s in F.DEV_SERIES})
    with ProcessPoolExecutor(max_workers=workers) as ex:
        folds = list(ex.map(_lolo_fold, [(lab, starts_n, x_full, tag) for lab in labs]))
    rows = [r for f in folds for r in f["rows"]]
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"lolo_{tag}_predictions_scores.csv", index=False)
    pd.DataFrame([p for f in folds for p in f["points"]]).to_csv(OUT / f"lolo_{tag}_points.csv", index=False)
    pd.DataFrame([{"Held-out lab": f["held"], **f["shared"], "Fold cost": f["fold_cost"], "Fold sigma": f["sigma"],
                   **{f"gap_{k}": v for k, v in f["gap_by_stage"].items()},
                   **{f"pred_sd_{k}": v for k, v in f["pred_sd"].items()}} for f in folds]).to_csv(
        OUT / f"lolo_{tag}_fold_parameters.csv", index=False)
    pd.DataFrame([{"Held-out lab": f["held"], "Series": sid, **v} for f in folds for sid, v in f["fold_f0"].items()]
                 ).to_csv(OUT / f"lolo_{tag}_fold_f0.csv", index=False)
    pd.DataFrame([{"Held-out lab": f["held"], "Lab": lab, "Scale": sc} for f in folds
                  for lab, sc in f["fold_scale"].items()]).to_csv(OUT / f"lolo_{tag}_fold_lab_scales.csv", index=False)
    lab_mean = df.groupby(["Model", "Held-out lab"])[["Cold log-RMSE", "Warm log-RMSE", "Warm k=3 log-RMSE",
                                                       "Cold MAPE %", "Warm MAPE %"]].mean()
    summ = lab_mean.groupby("Model").agg(["mean", "median"]).round(3)
    summ.to_csv(OUT / f"lolo_{tag}_summary.csv")
    print(summ.to_string())
    print(pd.DataFrame([{"lab": f["held"], **{k: round(v, 4) for k, v in f["shared"].items()}} for f in folds]))


def plot_fit(tag="dev_full"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    p, x = prob_from_fit(tag)
    shared, f0, s = p.unpack(x)
    n = p.ns; cols = 4; rows = int(np.ceil(n / cols))
    fig, axs = plt.subplots(rows, cols, figsize=(4.2 * cols, 3.1 * rows), squeeze=False)
    for i, (ax, ser) in enumerate(zip(axs.flat, p.series)):
        tt = np.linspace(0, max(ser["t"].max(), 1), 200)
        yh = p.predict(shared, f0[i], s[p.lab_idx[i]], ser, times=tt)
        ax.plot(ser["t"], ser["y"], "ko", ms=4, label="Measured (digitised)")
        ax.plot(tt, yh, "C0-", label="Fitted model")
        ax.set_title(f"{ser['id']}  ({ser['temp']:g} °C, f0={f0[i]:.2f})", fontsize=8)
        ax.grid(alpha=.2)
    for ax in list(axs.flat)[n:]:
        ax.axis("off")
    axs[0, 0].legend(fontsize=7)
    fig.supxlabel("Days from the series' time origin"); fig.supylabel("Ethylene (µL/kg/h)")
    fig.suptitle("Gwanpua (2018) ethylene module fitted to Ailsa Craig development series "
                 "(shared kinetics, per-series f_clim,0, per-lab scale)", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, .96))
    fig.savefig(OUT / f"fit_{tag}_series.png", dpi=140)
    plt.close(fig)
    print("saved", OUT / f"fit_{tag}_series.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["ident", "profile", "lolo", "plot"])
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--starts", type=int, default=12)
    ap.add_argument("--tag", default="dev_full" + F.RUN_SUFFIX)
    a = ap.parse_args()
    # Fix 2026-12-06 (code audit item 6): the tag must carry the development-set suffix, so a run on one set
    # can never overwrite the other set's files.
    if not a.tag.endswith(F.RUN_SUFFIX):
        raise SystemExit(f"--tag {a.tag!r} must end with {F.RUN_SUFFIX!r} for development set {F.DEV_SET_ID}")
    if a.mode == "ident":
        ident(a.tag)
    elif a.mode == "profile":
        profile(a.workers, tag=a.tag)
    elif a.mode == "plot":
        plot_fit(a.tag)
    else:
        lolo(a.workers, a.starts, a.tag)


if __name__ == "__main__":
    main()
