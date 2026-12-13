"""Calibration fit, Laplace SD and profiles (frozen protocol section 7). AI-written (Claude), 2026-12-10.

Objective (negative log posterior, up to constants):
  sum_i v_i sum_j w_ij [ log sd_ij + (z_ij - zhat_ij)^2 / (2 sd_ij^2) ],  sd_ij^2 = sigma^2 + sd_dig_ij^2,
  z = log(y + 0.1), zhat = log(efflux * exp(log_scale) + 0.1);  total point weight = N (data.add_weights);
  + priors: log theta25 ~ N(log theta_AC, 1), log kclim25 ~ N(log kclim_AC, 1), Ea_clim ~ N(59, SD) kJ/mol
    (SD 20 primary; 40 or None = flat as sensitivities), log lab scale ~ N(0, 0.6^2); logit f0 bounds only.
Parameter vector x (free entries only): log theta25, log kclim25, Ea (kJ/mol), logit f0 per f0 group,
  log lab scale(s), [log time-scale per series], log sigma.

Per-series timing random effect (added 2026-12-11; NOT part of the frozen primary analysis, off by default): with
Spec.time_re_sd = tau, each series i gets lt_i ~ N(0, tau^2) and is predicted on the warped clock t * exp(lt_i)
(a fruit lot whose development runs faster or slower). This is a pure clock warp: the whole curve is stretched in
time with the same efflux magnitude, so the take-off threshold f*(T) and the peak height are unchanged. Series without an lt entry (new series) use lt = 0. Motivation:
synthetic timing-noise recovery (docs/momotaro_evaluation_report.md 5b). Use only as a labelled sensitivity.

Per-series maturity random effect (added 2026-12-11; NOT part of the frozen primary analysis, off by default): with
Spec.f0_re_sd = s_f, each series i whose f0 group is shared with other series gets mf_i ~ N(0, s_f^2) added to its
group's logit f0 (a fruit lot that starts more or less ripe). Series that already have their own f0 get no mf
entry. For this autonomous ODE a different start on the same trajectory is equivalent to a time shift, so this term
also stands in for a lag (reports/Momotaro random effect fixes.md). Use only as a labelled sensitivity.

Lot-level timing random effect (added 2026-12-13; sensitivity only): Spec.time_re_level = "lot" gives one log
time-scale per f0 group (entry lt:lot:<group>), shared by all series of a harvest lot split across temperatures, so
lot timing cancels in the within-lot temperature contrast that carries Ea. Single-series groups behave as before.
The Laplace helpers (re_logdet, re_effective_df, re_marginal) assume per-series blocks and refuse this option.

Per-series lag random effect (added 2026-12-13; NOT part of the frozen primary analysis, off by default): with
Spec.shift_re_sd = delta (days), each series i gets sh_i ~ N(0, delta^2) and is predicted at clock time
max(t * exp(lt_i) + sh_i, 0): a lot that is sh_i days ahead (sh_i > 0) starts where the reference lot is on day
sh_i; a lot that is behind (sh_i < 0) is held at the start state for |sh_i| days. Unlike the maturity offset this
moves the whole state vector along the trajectory. Motivation: diagnostic sweep W2 (evaluation report 8b). Use
only as a labelled sensitivity.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import least_squares, minimize, minimize_scalar
from scipy.special import expit, logit

from . import model as M
from model.ailsa_craig import simulate_ac as S
from .data import C_LOG

SEED = 20261208
N_STARTS = 8
LN100, LN10 = np.log(100.0), np.log(10.0)
EA_BOUNDS = (20.0, 150.0)
F0_BOUNDS = (float(logit(0.001)), float(logit(0.999)))
SIGMA_BOUNDS = (np.log(0.01), np.log(3.0))
PENALTY = 1e10
LT_BOUNDS = (-1.5, 1.5)          # log time-scale: clocks between 0.22x and 4.5x
MF_BOUNDS = (-3.0, 3.0)          # logit-f0 maturity offset
SH_BOUNDS = (-6.0, 6.0)          # lag in days
RE_PREFIXES = ("lt:", "mf:", "sh:")


@dataclass
class Spec:
    """What is free and which priors apply (primary: all defaults)."""
    ea_fixed: float | None = None          # kJ/mol; E2 refit / fallback
    theta_fixed: float | None = None       # theta25 value; fallback
    ea_prior_sd: float | None = 20.0       # None = flat (bounds only)
    drop_prior: tuple = ()                 # names whose prior is removed ("ea", "theta", "kclim") for profiles
    per_series_f0: bool = False            # sensitivity: one f0 per A3 series
    scale_groups: tuple = ("DEV",)         # one log lab scale per group (per paper if a prefix is unreadable)
    kdiff25: float = M.KDIFF25
    fixed: dict = field(default_factory=dict)   # name -> value (profiles)
    time_re_sd: float | None = None        # tau of the per-series log time-scale random effect; None = frozen model
    f0_re_sd: float | None = None          # SD of the per-series logit-f0 (maturity) random effect; None = frozen model
    shift_re_sd: float | None = None       # SD (days) of the per-series lag random effect; None = frozen model
    time_re_level: str = "series"          # "series": one log time-scale per series; "lot": one per f0 group
                                           # (a harvest lot split across temperatures shares its clock; 2026-12-13)


def re_sd(spec, name):
    """Prior SD of a random-effect entry (lt:, mf: or sh:)."""
    return {"lt:": spec.time_re_sd, "mf:": spec.f0_re_sd, "sh:": spec.shift_re_sd}[name[:3]]


def f0_key(s, spec):
    return s["id"] if spec.per_series_f0 else s["f0_group"]


def scale_key(s, spec):
    return "DEV" if spec.scale_groups == ("DEV",) else s["experiment"]


def mf_ids(series, spec):
    """Series that get a maturity random effect: those sharing their f0 group with at least one other series."""
    if spec.f0_re_sd is None:
        return []
    keys = [f0_key(s, spec) for s in series]
    return [s["id"] for s, k in zip(series, keys) if keys.count(k) > 1]


def logit_f0(p, s, spec):
    """Series logit f0: group value plus the series' maturity offset (0 when it has none)."""
    return p[f"f0:{f0_key(s, spec)}"] + p.get(f"mf:{s['id']}", 0.0)


def layout(series, spec):
    for nm, v in (("time_re_sd", spec.time_re_sd), ("f0_re_sd", spec.f0_re_sd), ("shift_re_sd", spec.shift_re_sd)):
        if v is not None and not v > 0:
            raise ValueError(f"{nm} must be positive or None, got {v}")
    names = ["log_theta", "log_kclim", "ea"]
    names += [f"f0:{g}" for g in dict.fromkeys(f0_key(s, spec) for s in series)]
    names += [f"ls:{g}" for g in dict.fromkeys(scale_key(s, spec) for s in series)]
    if spec.time_re_level not in ("series", "lot"):
        raise ValueError(f"time_re_level must be 'series' or 'lot', got {spec.time_re_level}")
    if spec.time_re_sd is not None and spec.time_re_level == "series":
        names += [f"lt:{s['id']}" for s in series]
    elif spec.time_re_sd is not None:
        names += [f"lt:lot:{g}" for g in dict.fromkeys(s["f0_group"] for s in series)]
    names += [f"mf:{i}" for i in mf_ids(series, spec)]
    if spec.shift_re_sd is not None:
        names += [f"sh:{s['id']}" for s in series]
    names += ["log_sigma"]
    fixed = dict(spec.fixed)
    if spec.ea_fixed is not None:
        fixed["ea"] = spec.ea_fixed
    if spec.theta_fixed is not None:
        fixed["log_theta"] = np.log(spec.theta_fixed)
    free = [n for n in names if n not in fixed]
    return names, free, fixed


def bounds_for(name):
    if name == "log_theta":
        c = np.log(M.AC["theta25"]); return (c - LN100, c + LN100)
    if name == "log_kclim":
        c = np.log(M.AC["kclim25"]); return (c - LN100, c + LN100)
    if name == "ea":
        return EA_BOUNDS
    if name.startswith("f0:"):
        return F0_BOUNDS
    if name.startswith("ls:"):
        return (-LN10, LN10)
    if name.startswith("lt:"):
        return LT_BOUNDS
    if name.startswith("mf:"):
        return MF_BOUNDS
    if name.startswith("sh:"):
        return SH_BOUNDS
    if name == "log_sigma":
        return SIGMA_BOUNDS
    raise KeyError(name)


def unpack(x, series, spec):
    names, free, fixed = layout(series, spec)
    p = dict(fixed)
    p.update(dict(zip(free, x)))
    return p


def warped_t(p, s):
    """Observation times on the series' own clock, max(t * exp(lt) + sh, 0); unchanged when the series has no lt
    or sh entry."""
    lt = p.get(f"lt:{s['id']}")
    if lt is None:
        lt = p.get(f"lt:lot:{s.get('f0_group')}", 0.0)
    sh = p.get(f"sh:{s['id']}", 0.0)
    t = s["t"] if lt == 0.0 else s["t"] * np.exp(lt)
    return t if sh == 0.0 else np.clip(t + sh, 0.0, None)


def predict_series(p, s, spec):
    """Predicted efflux for development series s under parameter dict p (lab-scaled)."""
    f0 = float(expit(logit_f0(p, s, spec)))
    return M.efflux(warped_t(p, s), np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"], f0, s["temp_c"],
                    log_scale=p[f"ls:{scale_key(s, spec)}"], kdiff25=spec.kdiff25)


def predict_all(p, series, spec):
    """Predictions for all series; series at one temperature with their own f0 are solved as one stacked ODE
    system (simulate_ac.simulate_efflux_multi: same equations, start and units). Raises on solver failure."""
    th, kc, ea = np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"]
    vmax = spec.kdiff25 * M.KM_CLIM / th
    out = {}
    groups = {}
    for s in series:
        groups.setdefault(s["temp_c"], []).append(s)
    for temp, grp in groups.items():
        f0s = np.array([float(expit(logit_f0(p, s, spec))) for s in grp])
        if len(grp) == 1:
            out[grp[0]["id"]] = predict_series(p, grp[0], spec)
            continue
        tw = [warped_t(p, s) for s in grp]
        tu = np.unique(np.concatenate(tw))
        Y = S.simulate_efflux_multi(tu, vmax, M.to_ref(spec.kdiff25, S.EA_DIFF), M.to_ref(kc, ea), M.KM_CLIM, f0s,
                                    temp, ea_clim=ea, c0_mode="qss")
        for s, ts, row in zip(grp, tw, Y):
            out[s["id"]] = row[np.searchsorted(tu, ts)] * np.exp(p[f"ls:{scale_key(s, spec)}"])
    return out


def residuals(p, series, spec):
    """Per-point log residuals r, weights v_i w_ij and digitisation SDs, concatenated over series."""
    pred = predict_all(p, series, spec)
    r, w, d = [], [], []
    for s in series:
        yhat = pred[s["id"]]
        if not np.all(np.isfinite(yhat)):
            raise RuntimeError("non-finite prediction")
        r.append(s["z"] - np.log(np.clip(yhat, 0, None) + C_LOG))
        w.append(s["v"] * s["w"])
        d.append(s["sd_dig"])
    return np.concatenate(r), np.concatenate(w), np.concatenate(d)


def data_nll(p, series, spec):
    try:
        r, w, d = residuals(p, series, spec)
    except (RuntimeError, ValueError):
        return PENALTY
    sd2 = np.exp(2 * p["log_sigma"]) + d ** 2
    return float(np.sum(w * (0.5 * np.log(sd2) + 0.5 * r ** 2 / sd2)))


def prior_nll(p, spec):
    out = 0.0
    if "theta" not in spec.drop_prior and spec.theta_fixed is None:
        out += 0.5 * (p["log_theta"] - np.log(M.AC["theta25"])) ** 2
    if "kclim" not in spec.drop_prior:
        out += 0.5 * (p["log_kclim"] - np.log(M.AC["kclim25"])) ** 2
    if "ea" not in spec.drop_prior and spec.ea_fixed is None and spec.ea_prior_sd is not None:
        out += 0.5 * ((p["ea"] - 59.0) / spec.ea_prior_sd) ** 2
    for k, v in p.items():
        if k.startswith("ls:"):
            out += 0.5 * (v / 0.6) ** 2
        elif k.startswith("lt:") and spec.time_re_sd is not None:
            out += 0.5 * (v / spec.time_re_sd) ** 2
        elif k.startswith("mf:") and spec.f0_re_sd is not None:
            out += 0.5 * (v / spec.f0_re_sd) ** 2
        elif k.startswith("sh:") and spec.shift_re_sd is not None:
            out += 0.5 * (v / spec.shift_re_sd) ** 2
    return float(out)


def objective(x, series, spec):
    p = unpack(x, series, spec)
    d = data_nll(p, series, spec)
    return d if d >= PENALTY else d + prior_nll(p, spec)


def start_points(series, spec, n_starts=N_STARTS, seed=SEED, centre=None):
    """Start 0: Ailsa Craig theta and kclim(25 C), Ea 59, every logit f0 = logit 0.24, log scale 0, sigma 0.5;
    starts 1..: jittered (SD 0.5 on log and logit scales, 15 kJ/mol on Ea), clipped to the bounds."""
    names, free, fixed = layout(series, spec)
    base = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": 59.0,
            "log_sigma": np.log(0.5)}
    if centre is not None:
        base.update(centre)
    x0 = []
    for n in free:
        if n in base:
            x0.append(base[n])
        elif n.startswith("f0:"):
            x0.append(float(logit(0.24)) if centre is None or n not in centre else centre[n])
        elif n.startswith("ls:") or n.startswith(RE_PREFIXES):
            x0.append(0.0 if centre is None or n not in centre else centre[n])
    x0 = np.array(x0, float)
    rng = np.random.default_rng(seed)
    sds = np.array([15.0 if n == "ea" else (re_sd(spec, n) if n.startswith(RE_PREFIXES) else 0.5) for n in free])
    bnds = np.array([bounds_for(n) for n in free])
    pts = [np.clip(x0, bnds[:, 0], bnds[:, 1])]
    for _ in range(n_starts - 1):
        pts.append(np.clip(x0 + rng.normal(0, sds), bnds[:, 0] + 1e-9, bnds[:, 1] - 1e-9))
    return pts


def prior_resid(p, spec):
    """Prior terms as residuals (sum of squares / 2 = prior_nll)."""
    out = []
    if "theta" not in spec.drop_prior and spec.theta_fixed is None and "log_theta" not in spec.fixed:
        out.append(p["log_theta"] - np.log(M.AC["theta25"]))
    if "kclim" not in spec.drop_prior and "log_kclim" not in spec.fixed:
        out.append(p["log_kclim"] - np.log(M.AC["kclim25"]))
    if ("ea" not in spec.drop_prior and spec.ea_fixed is None and spec.ea_prior_sd is not None
            and "ea" not in spec.fixed):
        out.append((p["ea"] - 59.0) / spec.ea_prior_sd)
    out += [v / 0.6 for k, v in p.items() if k.startswith("ls:") and k not in spec.fixed]
    if spec.time_re_sd is not None:
        out += [v / spec.time_re_sd for k, v in p.items() if k.startswith("lt:") and k not in spec.fixed]
    if spec.f0_re_sd is not None:
        out += [v / spec.f0_re_sd for k, v in p.items() if k.startswith("mf:") and k not in spec.fixed]
    if spec.shift_re_sd is not None:
        out += [v / spec.shift_re_sd for k, v in p.items() if k.startswith("sh:") and k not in spec.fixed]
    return np.array(out)


def _sigma_step(p, series, spec):
    r, w, d = residuals(p, series, spec)
    f = lambda ls: float(np.sum(w * (0.5 * np.log(np.exp(2 * ls) + d ** 2) + 0.5 * r ** 2 / (np.exp(2 * ls) + d ** 2))))
    return float(minimize_scalar(f, bounds=SIGMA_BOUNDS, method="bounded", options={"xatol": 1e-9}).x)


def optimise_one(x0, series, spec, max_alt=30):
    """Alternate (a) weighted Gauss-Newton least squares on all free parameters except log sigma, sigma fixed
    (the objective is then an exact sum of squares plus constants), and (b) the 1-D sigma update; then polish
    jointly with L-BFGS-B on the full objective. Returns a scipy-like result (x, fun, success, message)."""
    names, free, fixed = layout(series, spec)
    isg = free.index("log_sigma")
    sub = [n for n in free if n != "log_sigma"]
    lo = np.array([bounds_for(n)[0] for n in sub]); hi = np.array([bounds_for(n)[1] for n in sub])
    x = np.array(x0, float)
    ls = x[isg]
    xs = np.clip(np.delete(x, isg), lo + 1e-9, hi - 1e-9)
    msg = ""
    for _ in range(max_alt):
        def res(xx):
            p = {**fixed, **dict(zip(sub, xx)), "log_sigma": ls}
            try:
                r, w, d = residuals(p, series, spec)
            except (RuntimeError, ValueError):
                return np.full(sum(len(s["t"]) for s in series) + len(prior_resid(p, spec)), 1e5)
            return np.r_[np.sqrt(w / (np.exp(2 * ls) + d ** 2)) * r, prior_resid(p, spec)]
        r1 = least_squares(res, xs, bounds=(lo, hi), method="trf", x_scale="jac", diff_step=1e-7,
                           ftol=1e-12, xtol=1e-12, gtol=1e-10, max_nfev=2000)
        xs = r1.x
        p = {**fixed, **dict(zip(sub, xs)), "log_sigma": ls}
        try:
            ls_new = _sigma_step(p, series, spec)
        except (RuntimeError, ValueError):
            break
        done = abs(ls_new - ls) < 1e-7
        ls = ls_new
        msg = r1.message
        if done:
            break
    x = np.insert(xs, isg, ls)
    bnds = [bounds_for(n) for n in free]
    pol = minimize(objective, x, args=(series, spec), method="L-BFGS-B", bounds=bnds,
                   options={"maxiter": 500, "ftol": 1e-13, "gtol": 1e-8, "eps": 1e-7})
    fx = objective(x, series, spec)
    if pol.fun <= fx:
        x, fx = pol.x, float(pol.fun)
    # converged: projected gradient of the full objective small (central differences)
    g = np.zeros_like(x)
    for i, n in enumerate(free):
        h = 1e-5 if n != "ea" else 1e-3
        b = bounds_for(n)
        if x[i] - h <= b[0] or x[i] + h >= b[1]:
            continue
        e = np.zeros_like(x); e[i] = h
        g[i] = (objective(x + e, series, spec) - objective(x - e, series, spec)) / (2 * h) * (1.0 if n != "ea" else 1.0)
    ok = fx < PENALTY and float(np.max(np.abs(g))) < 1e-3
    return {"x": x, "fun": fx, "success": bool(ok), "message": f"{msg}; max|grad| {np.max(np.abs(g)):.2e}"}


def optimise(series, spec, starts, workers=1):
    if workers > 1 and len(starts) > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(min(workers, len(starts))) as ex:
            res = list(ex.map(optimise_one, starts, [series] * len(starts), [spec] * len(starts)))
    else:
        res = [optimise_one(x0, series, spec) for x0 in starts]
    vals = np.array([r["fun"] for r in res])
    return res[int(vals.argmin())], vals


VERIFY_TOL = 1e-4
VERIFY_ROUNDS = 3


def verify(x, fx, series, spec):
    """Derivative-free convergence check (decided 2026-12-10 on synthetic data, before any Momotaro fit): a Powell
    search from the solution. Converged if it cannot lower the objective by more than VERIFY_TOL; any improvement is
    kept. A gradient test is not used: when a batch's f0 lies at the take-off threshold f*(T) the objective has a
    near-kink (lag time diverges as the gap goes to 0), where finite-difference gradients stay large at a true
    optimum (synthetic replicate: Powell and L-BFGS-B agreed to 1e-5 while max|grad| was 1.3)."""
    names, free, fixed = layout(series, spec)
    bnds = [bounds_for(n) for n in free]
    # Repeated up to VERIFY_ROUNDS times (added 2026-12-10, synthetic data only): the check passes when a Powell
    # search from the point being returned cannot improve it by more than VERIFY_TOL. A single round flagged a
    # converged fit as failed after one Powell step of 0.0026 that a second round confirmed (gain -3e-8).
    gain = np.inf
    for _ in range(VERIFY_ROUNDS):
        pol = minimize(objective, x, args=(series, spec), method="Powell", bounds=bnds,
                       options={"maxiter": 20000, "xtol": 1e-8, "ftol": 1e-12})
        gain = fx - float(pol.fun)
        if pol.fun < fx:
            x, fx = pol.x, float(pol.fun)
        if gain <= VERIFY_TOL:
            break
    return x, fx, bool(np.isfinite(fx) and fx < PENALTY and gain <= VERIFY_TOL), gain


def fit(series, spec=Spec(), n_starts=N_STARTS, seed=SEED, centre=None, workers=1, check=True):
    starts = start_points(series, spec, n_starts, seed, centre)
    best, vals = optimise(series, spec, starts, workers)
    names, free, fixed = layout(series, spec)
    x, fx, success, gain = best["x"], float(best["fun"]), None, None
    if check:
        x, fx, success, gain = verify(x, fx, series, spec)
    p = unpack(x, series, spec)
    at_bound = {}
    for n, v in zip(free, x):
        lo, hi = bounds_for(n)
        tol = 1.0 if n == "ea" else 0.01 * (hi - lo)        # protocol: 1 % of range; 1 kJ/mol for Ea
        at_bound[n] = bool(v - lo <= tol or hi - v <= tol)
    return {"x": x, "free": free, "params": p, "objective": fx, "success": success, "verify_gain": gain,
            "message": best["message"], "start_objectives": vals,
            "starts_reaching_best": int(np.sum(vals - vals.min() < 1e-4)), "at_bound": at_bound,
            "weights": {s["id"]: s["v"] for s in series}}


def numeric_hessian(fun, x, h=None):
    x = np.asarray(x, float)
    n = x.size
    h = np.full(n, 1e-3) if h is None else h
    H = np.zeros((n, n))
    f0 = fun(x)
    for i in range(n):
        for j in range(i, n):
            ei, ej = np.eye(n)[i] * h[i], np.eye(n)[j] * h[j]
            if i == j:
                H[i, i] = (fun(x + ei) - 2 * f0 + fun(x - ei)) / h[i] ** 2
            else:
                H[i, j] = H[j, i] = (fun(x + ei + ej) - fun(x + ei - ej) - fun(x - ei + ej) + fun(x - ei - ej)) / (
                    4 * h[i] * h[j])
    return H


def laplace_sd(res, series, spec, name="ea", k=0.05):
    """Posterior SD of one parameter from the inverse Hessian of the full objective at the mode.
    Finite-difference steps are scaled to each parameter's own curvature, h_i = k / sqrt(|d2f/dx_i^2|) (first a
    pilot diagonal with fixed steps): with equal steps in kJ/mol and log units the cross terms were wrong and the
    Hessian showed a spurious near-zero eigenvalue along Ea (synthetic check 2026-12-10: fixed steps gave no valid
    SD; scaled steps k = 0.1 / 0.03 gave 8.7 / 8.3 kJ/mol against 8.4 from the re-optimised profile curvature)."""
    free, x = res["free"], np.asarray(res["x"], float)
    fun = lambda xx: objective(xx, series, spec)
    f0 = fun(x)
    d = np.zeros(x.size)
    for i, n in enumerate(free):
        h = 0.5 if n == "ea" else 1e-3
        e = np.zeros_like(x); e[i] = h
        d[i] = (fun(x + e) - 2 * f0 + fun(x - e)) / h ** 2
    if np.any(~np.isfinite(d)) or np.any(d <= 0):
        return float("nan"), False
    H = numeric_hessian(fun, x, k / np.sqrt(d))
    try:
        pd_ok = bool(np.all(np.linalg.eigvalsh(H) > 0))
        var = np.linalg.inv(H)[free.index(name), free.index(name)]
    except np.linalg.LinAlgError:
        return float("nan"), False
    return (float(np.sqrt(var)) if pd_ok and var > 0 else float("nan")), pd_ok


def re_names(p, s):
    """Random-effect entries of series s present in parameter dict p (lt, mf, then sh)."""
    return [k for k in (f"lt:{s['id']}", f"mf:{s['id']}", f"sh:{s['id']}") if k in p]


def re_logdet(p, series, spec, h=1e-3):
    """Laplace correction 0.5 * sum_i log det H_i for the per-series random effects (added 2026-12-12; sensitivity
    only). H_i is the Gauss-Newton Hessian of series i's data term plus its random-effect prior with respect to that
    series' own random effects (lt_i, mf_i, sh_i). Each random effect enters only its own series, so the joint Hessian of
    the random effects is block diagonal and these blocks give its log determinant. Derivatives of the log
    prediction by central differences on single-series solves. Returns 0 when no random effect is on.
    Limits (independent code review 2026-12-12): this is the Laplace term evaluated at the joint (h-likelihood) mode,
    with sigma, f0 and scales still optimised jointly, so profile values built from it are upper bounds on the true
    marginal profile and the known joint-mode underestimate of sigma is not corrected; near the take-off kink J can
    jump, making the profile non-smooth. Treat laplace_re intervals as a sensitivity to be checked by simulation."""
    if any(k.startswith("lt:lot:") for k in p):
        raise NotImplementedError("lot-level time random effects cross series; per-series blocks do not apply")
    total = 0.0
    sig2 = np.exp(2 * p["log_sigma"])
    for s in series:
        names = re_names(p, s)
        if not names:
            continue
        w = s["v"] * s["w"]
        sd2 = sig2 + s["sd_dig"] ** 2
        J = []
        for n in names:
            up, dn = dict(p), dict(p)
            up[n] += h; dn[n] -= h
            yu = np.log(np.clip(predict_series(up, s, spec), 0, None) + C_LOG)
            yd = np.log(np.clip(predict_series(dn, s, spec), 0, None) + C_LOG)
            J.append((yu - yd) / (2 * h))
        J = np.array(J)
        H = (J * (w / sd2)) @ J.T
        for k, n in enumerate(names):
            H[k, k] += 1.0 / re_sd(spec, n) ** 2
        sign, ld = np.linalg.slogdet(H)
        if sign <= 0 or not np.isfinite(ld):
            raise RuntimeError("random-effect Hessian block not positive definite")
        total += 0.5 * ld
    return float(total)


def re_effective_df(p, series, spec, h=1e-3):
    """Effective number of parameters used by the random effects (added 2026-12-13; diagnostic for the joint-mode
    sigma shortfall, research note joint_map_bias.md): sum over series of tr[G (G + P)^-1], G the Gauss-Newton data
    Hessian block of that series' random effects and P their prior precision. Also returns the residual count N and
    a REML-type corrected sigma, sigma * sqrt(N / (N - p_fixed - df)), with p_fixed the free non-random parameters
    other than sigma. Diagnostic only: it does not change any fit. Indicative only (code review 12-13): the scaling
    ignores the fixed digitisation SD (under-corrects where sd_dig is comparable to sigma) and counts
    prior-constrained fixed effects as full degrees of freedom (over-corrects)."""
    if any(k.startswith("lt:lot:") for k in p):
        raise NotImplementedError("lot-level time random effects cross series; per-series blocks do not apply")
    df = 0.0
    sig2 = np.exp(2 * p["log_sigma"])
    n_obs = 0
    for s in series:
        n_obs += len(s["t"])
        names = re_names(p, s)
        if not names:
            continue
        w = s["v"] * s["w"]; sd2 = sig2 + s["sd_dig"] ** 2
        J = []
        for n in names:
            up, dn = dict(p), dict(p); up[n] += h; dn[n] -= h
            J.append((np.log(np.clip(predict_series(up, s, spec), 0, None) + C_LOG)
                      - np.log(np.clip(predict_series(dn, s, spec), 0, None) + C_LOG)) / (2 * h))
        J = np.array(J); G = (J * (w / sd2)) @ J.T
        P = np.diag([1.0 / re_sd(spec, n) ** 2 for n in names])
        df += float(np.trace(G @ np.linalg.inv(G + P)))
    free = layout(series, spec)[1]
    p_fixed = sum(1 for n in free if not n.startswith(RE_PREFIXES) and n != "log_sigma")
    denom = n_obs - p_fixed - df
    corr = float(np.sqrt(sig2 * n_obs / denom)) if denom > 0 else float("nan")
    return {"re_df": df, "n_obs": n_obs, "p_fixed": p_fixed, "sigma": float(np.sqrt(sig2)), "sigma_reml_type": corr}


def _series_h(p, s, spec, names, b):
    """Negative log of series s's data likelihood times its random-effect prior (no 2*pi constants), at RE values b."""
    q = dict(p); q.update(zip(names, b))
    try:
        yhat = predict_series(q, s, spec)
    except (RuntimeError, ValueError):
        return PENALTY
    if not np.all(np.isfinite(yhat)):
        return PENALTY
    r = s["z"] - np.log(np.clip(yhat, 0, None) + C_LOG)
    w = s["v"] * s["w"]; sd2 = np.exp(2 * q["log_sigma"]) + s["sd_dig"] ** 2
    out = float(np.sum(w * (0.5 * np.log(sd2) + 0.5 * r ** 2 / sd2)))
    return out + float(sum(0.5 * (v / re_sd(spec, n)) ** 2 for n, v in zip(names, b)))


def re_marginal(p, series, spec, n_nodes=15, h=1e-3):
    """Per-series marginal over the random effects at fixed effects p (added 2026-12-13; W1 check of the Laplace
    correction, research note joint_map_bias.md). For each series: inner mode b_hat of h_i(b), Gauss-Newton Hessian
    H there, then -log of the integral of exp(-h_i) by (a) Laplace, h_i(b_hat) + 0.5 log det H - (k/2) log 2 pi, and
    (b) adaptive Gauss-Hermite quadrature with n_nodes per dimension centred at b_hat and scaled by H^-1/2 (Pinheiro &
    Bates 1995). Series without random effects contribute their data term to both. Returns dict with totals
    'laplace' and 'aghq' and per-series values. Diagnostic only; sigma and the fixed effects are not changed."""
    if any(k.startswith("lt:lot:") for k in p):
        raise NotImplementedError("lot-level time random effects cross series; per-series blocks do not apply")
    xg, wg = np.polynomial.hermite.hermgauss(n_nodes)
    tot_l = tot_q = 0.0; per = {}
    sig2 = np.exp(2 * p["log_sigma"])
    for s in series:
        names = [k for k in (f"lt:{s['id']}", f"mf:{s['id']}", f"sh:{s['id']}") if
                 k in layout(series, spec)[1]]
        if not names:
            v = _series_h(p, s, spec, [], [])
            tot_l += v; tot_q += v; per[s["id"]] = (v, v); continue
        k = len(names)
        b0 = np.array([p.get(n, 0.0) for n in names], float)
        bnds = [bounds_for(n) for n in names]
        res = minimize(lambda b: _series_h(p, s, spec, names, b), b0, method="L-BFGS-B", bounds=bnds)
        bh = res.x; hmin = float(res.fun)
        q = dict(p); q.update(zip(names, bh))
        w = s["v"] * s["w"]; sd2 = sig2 + s["sd_dig"] ** 2
        J = []
        for n in names:
            up, dn = dict(q), dict(q); up[n] += h; dn[n] -= h
            J.append((np.log(np.clip(predict_series(up, s, spec), 0, None) + C_LOG)
                      - np.log(np.clip(predict_series(dn, s, spec), 0, None) + C_LOG)) / (2 * h))
        J = np.array(J); H = (J * (w / sd2)) @ J.T + np.diag([1.0 / re_sd(spec, n) ** 2 for n in names])
        sign, ld = np.linalg.slogdet(H)
        lap = hmin + 0.5 * ld - 0.5 * k * np.log(2 * np.pi)
        L = np.linalg.cholesky(np.linalg.inv(H))
        grids = np.meshgrid(*([xg] * k), indexing="ij"); wgrid = np.meshgrid(*([wg] * k), indexing="ij")
        X = np.stack([g.ravel() for g in grids], 1); W = np.prod(np.stack([g.ravel() for g in wgrid], 1), 1)
        vals = []
        for x in X:
            b = bh + np.sqrt(2.0) * L @ x
            vals.append(-(_series_h(p, s, spec, names, b) - hmin) + float(x @ x))
        vals = np.array(vals)
        integ = np.sum(W * np.exp(vals))          # integral of exp(-(h - hmin)) / (sqrt(2)^k |L|)
        aghq = hmin - np.log(integ) - 0.5 * k * np.log(2.0) - float(np.sum(np.log(np.diag(L))))
        tot_l += lap; tot_q += aghq; per[s["id"]] = (float(lap), float(aghq))
    return {"laplace": float(tot_l), "aghq": float(tot_q), "per_series": per}


def profile_interval(series, spec, name, res_free=None, tol=None, n_starts=2, seed=SEED, laplace_re=False):
    """95 % profile interval of `name` with its own prior removed: re-optimised minimum + 1.92 (protocol sections
    7, D1). Bisection on each side from the prior-free minimiser, warm-started. Returns (lo, hi, minimiser,
    cut_lo, cut_hi); a side cut at the bound returns the bound and cut_* = True.
    laplace_re=True (sensitivity, 2026-12-12): each profile value is the joint-MAP objective plus re_logdet at its
    optimum, i.e. a Laplace-marginal profile over the random effects evaluated at the joint mode (the fixed effects
    are still optimised jointly with the random effects; the minimiser reported is the joint-MAP one)."""
    pname = {"ea": "ea", "log_theta": "theta", "log_kclim": "kclim"}[name]
    sp0 = Spec(**{**spec.__dict__, "drop_prior": tuple(set(spec.drop_prior) | {pname})})
    if laplace_re and spec.time_re_sd is not None and spec.time_re_level == "lot":
        raise NotImplementedError("laplace_re needs per-series random-effect blocks; not available with a lot clock")
    if res_free is None:
        res_free = fit(series, sp0, n_starts=n_starts, seed=seed)
    corr = (lambda q: re_logdet(q, series, sp0)) if laplace_re else (lambda q: 0.0)
    fmin, xhat = res_free["objective"] + corr(res_free["params"]), res_free["params"][name]
    tol = tol if tol is not None else (0.5 if name == "ea" else 0.01)
    lo_b, hi_b = bounds_for(name)

    def prof(v):
        spv = Spec(**{**sp0.__dict__, "fixed": {**sp0.fixed, name: v}})
        centre = {k: val for k, val in res_free["params"].items() if k != name}
        r = fit(series, spv, n_starts=1, seed=seed, centre=centre, check=False)
        try:
            c = corr(r["params"])
        except RuntimeError:          # solver failure or non-PD block: treat this Ea value as outside the interval
            return np.inf
        return r["objective"] + c - fmin

    def side(edge):
        if prof(edge) <= 1.92:
            return edge, True
        a, b = xhat, edge
        while abs(b - a) > tol:
            m = 0.5 * (a + b)
            if prof(m) <= 1.92:
                a = m
            else:
                b = m
        return 0.5 * (a + b), False
    lo, cut_lo = side(lo_b)
    hi, cut_hi = side(hi_b)
    return lo, hi, xhat, cut_lo, cut_hi


def profile_curve(series, spec, name, grid, res_free=None, n_starts=2, seed=SEED, aghq_below=None, n_nodes=15):
    """Profile of `name` (own prior removed, as profile_interval) on a fixed grid (added 2026-12-13; calibration
    study, sensitivity only). Walks outward from the prior-free minimiser, warm-starting each grid fit from its
    inner neighbour. At every point it also evaluates re_logdet, so one pass gives both the joint-MAP profile and the
    Laplace-corrected one (NaN where the correction fails). Returns a dict: grid (sorted, minimiser inserted),
    dev_joint and dev_laplace (objective minus the minimum, NOT doubled; the 95 % chi-square cut is 1.92), xhat,
    and the per-point objective and correction. With aghq_below = c, points whose joint deviation is below c also
    get the marginal over the random effects at that point's fitted fixed effects by Laplace (inner modes
    re-optimised) and by adaptive Gauss-Hermite quadrature (re_marginal), plus the fixed-effect priors, as
    'marg_laplace' and 'marg_aghq' (NaN elsewhere): a W1 check of the Laplace correction where it matters."""
    pname = {"ea": "ea", "log_theta": "theta", "log_kclim": "kclim"}[name]
    sp0 = Spec(**{**spec.__dict__, "drop_prior": tuple(set(spec.drop_prior) | {pname})})
    if res_free is None:
        res_free = fit(series, sp0, n_starts=n_starts, seed=seed)
    xhat = float(res_free["params"][name])
    lo_b, hi_b = bounds_for(name)
    g = np.unique(np.clip(np.append(np.asarray(grid, float), xhat), lo_b, hi_b))
    obj = np.full(g.size, np.nan); cor = np.full(g.size, np.nan)
    pars = [None] * g.size
    i0 = int(np.argmin(np.abs(g - xhat)))

    lot_clock = spec.time_re_sd is not None and spec.time_re_level == "lot"

    def corr(q):
        if lot_clock:
            return np.nan
        try:
            return re_logdet(q, series, sp0)
        except RuntimeError:
            return np.nan
    obj[i0] = res_free["objective"]; cor[i0] = corr(res_free["params"]); pars[i0] = res_free["params"]
    for order in (range(i0 + 1, g.size), range(i0 - 1, -1, -1)):
        prev = res_free["params"]
        for i in order:
            spv = Spec(**{**sp0.__dict__, "fixed": {**sp0.fixed, name: float(g[i])}})
            centre = {k: v for k, v in prev.items() if k != name}
            r = fit(series, spv, n_starts=1, seed=seed, centre=centre, check=False)
            obj[i] = r["objective"]; cor[i] = corr(r["params"]); prev = r["params"]; pars[i] = r["params"]
    # guard against a bad warm-start chain (code review 12-13, finding 3): every failed point, and every point near
    # the interval (provisional deviation < 8), is refitted from the free fit (as profile_interval does) and the
    # lower objective is kept
    dev0 = obj - np.nanmin(obj)
    for i in range(g.size):
        if i == i0 or not (obj[i] >= PENALTY or not np.isfinite(obj[i]) or dev0[i] < 8.0):
            continue
        spv = Spec(**{**sp0.__dict__, "fixed": {**sp0.fixed, name: float(g[i])}})
        centre = {k: v for k, v in res_free["params"].items() if k != name}
        r = fit(series, spv, n_starts=1, seed=seed, centre=centre, check=False)
        if np.isfinite(r["objective"]) and r["objective"] < obj[i]:
            obj[i] = r["objective"]; cor[i] = corr(r["params"]); pars[i] = r["params"]
    obj[obj >= PENALTY] = np.nan
    # the grid fits can find a lower objective than the free fit (another basin); keep the true minimum
    dev_j = obj - np.nanmin(obj)
    tot = obj + cor
    dev_l = tot - np.nanmin(tot) if np.isfinite(tot).any() else np.full(g.size, np.nan)
    out = {"grid": g.tolist(), "dev_joint": dev_j.tolist(), "dev_laplace": dev_l.tolist(), "xhat": xhat,
           "objective": obj.tolist(), "correction": cor.tolist(), "free_objective": float(res_free["objective"])}
    if lot_clock:
        out["laplace_unavailable"] = "lot-level clock: per-series Laplace blocks do not apply"
    if aghq_below is not None and not lot_clock:
        ml = np.full(g.size, np.nan); mq = np.full(g.size, np.nan)
        for i in np.flatnonzero(np.isfinite(dev_j) & (dev_j < aghq_below)):
            q = pars[i]
            fixed_prior = prior_nll({k: v for k, v in q.items() if not k.startswith(RE_PREFIXES)}, sp0)
            try:
                m = re_marginal(q, series, sp0, n_nodes=n_nodes)
                ml[i] = m["laplace"] + fixed_prior; mq[i] = m["aghq"] + fixed_prior
            except Exception:
                pass
        out["marg_laplace"] = ml.tolist(); out["marg_aghq"] = mq.tolist()
    return out


def interval_from_curve(grid, dev, cut=1.92):
    """Interval {x : dev(x) <= cut} from a profile on a grid, linear interpolation at the crossings, taken as the
    hull of the points below the cut (a sensitivity reading; a curve with two separate dips gives the hull).
    Returns (lo, hi, cut_lo, cut_hi); a side still below the cut at the grid edge, or next to a missing (NaN) value,
    returns that last point and True (unresolved on that side; code review 12-13, finding 4)."""
    g = np.asarray(grid, float); d = np.asarray(dev, float)
    ok = np.isfinite(d) & (d <= cut)
    if not ok.any():
        return float("nan"), float("nan"), False, False
    idx = np.flatnonzero(ok); a, b = idx[0], idx[-1]

    def cross(i, j):
        if not np.isfinite(d[j]):
            return g[i], True
        return g[i] + (cut - d[i]) * (g[j] - g[i]) / (d[j] - d[i]), False
    lo, ulo = (g[0], True) if a == 0 else cross(a, a - 1)
    hi, uhi = (g[-1], True) if b == g.size - 1 else cross(b, b + 1)
    return float(lo), float(hi), bool(ulo), bool(uhi)
