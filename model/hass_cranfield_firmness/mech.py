"""Mechanistic per-fruit firmness forecaster (protocol 'mechanistic').

Kinetics: Gwanpua et al. (2018) eight-state model, published Table 2 values and activation
energies, taken unchanged from model/Hass Avocado ML/step_2/mechanism.py (rhs, rates_at). Firmness
obeys F(t) = Ffix + (F0 - Ffix) r(t), where r depends only on the fruit's maturity fclim0,
temperature and chamber ethylene, so r is tabulated once per condition on a maturity grid.

Per fruit: (logit fclim0, log F0) on a grid, with a normal population prior on each.
Measurement: frequency = a + b log F + noise(sd). Population parameters are fitted by exact
marginal likelihood (grid quadrature) on training fruit; a fruit's forecast is its exact grid
posterior given its first k readings.
"""
from __future__ import annotations

import math
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize
from scipy.special import logsumexp

import data as D

sys.path.insert(0, str(D.ROOT / "model" / "Hass Avocado ML" / "step_2"))
import mechanism as M  # noqa: E402

PHI = np.linspace(-9.0, 4.0, 66)             # logit fclim0 grid (step 0.2)
U = np.linspace(np.log(20.0), np.log(600.0), 31)   # log F0 grid (N, Gwanpua probe scale)
FFIX = M.FIRMNESS_FLOOR                      # published 5.0 N
DAY_GRID = np.round(np.arange(0.0, 12.0001, 0.05), 4)
BOX_LEVELS = np.r_[0.0, np.geomspace(0.03, 30.0, 7)]    # uL/L candidates for the closed box
R_GAS, P_ATM = 8.314, 101325.0


def _ppm_to_mol_m3(ppm, T_C):
    return ppm * 1e-6 * P_ATM / (R_GAS * (T_C + 273.15))


def chamber_profile(treatment, T_C, box_ppm=0.0):
    """Chamber ethylene (mol/m3) as a function of day, per protocol."""
    if treatment == "ethyl":
        hi = _ppm_to_mol_m3(100.0, T_C)
        return lambda t: hi if t < 1.0 else 0.0
    if treatment == "box non":
        level = _ppm_to_mol_m3(box_ppm, T_C)
        return lambda t: level
    return lambda t: 0.0


def softening_table(treatment, T_C, box_ppm=0.0, rate_mult=1.0):
    """r(t) = (F - Ffix)/(F0 - Ffix) on DAY_GRID for every maturity in PHI: shape (len(PHI), len(DAY_GRID))."""
    T = T_C + 273.15
    rates = tuple(rate_mult * k if i else k for i, k in enumerate(M.rates_at(T, M.PUBLISHED)))
    # rates = (diffusion, ripening, softening, colour); multiplier acts on the three ripening rates
    chamber = chamber_profile(treatment, T_C, box_ppm)
    out = np.empty((len(PHI), len(DAY_GRID)))
    for i, phi in enumerate(PHI):
        y0 = list(M.initial_state(rates[0]))
        y0[1] = 1.0 / (1.0 + math.exp(-phi))
        sol = solve_ivp(lambda t, y: M.rhs(y, chamber(t), M.PUBLISHED[0], rates), (0.0, DAY_GRID[-1]), y0,
                        t_eval=DAY_GRID, method="LSODA", rtol=1e-8, atol=M.STATE_ATOL, max_step=0.1)
        if not sol.success:
            raise RuntimeError(sol.message)
        out[i] = (sol.y[4] - FFIX) / (y0[4] - FFIX)
    return np.clip(out, 0.0, 1.0)


def at_days(table, days):
    idx = np.searchsorted(DAY_GRID, np.asarray(days, float) - 1e-9)
    return table[:, idx]


class Mechanistic:
    """Hierarchical per-fruit model; tables keyed by (treatment, temperature)."""

    def __init__(self, rate_mult=1.0):
        self.rate_mult = rate_mult
        self._cache = {}

    def table(self, treatment, T_C, box_ppm=0.0):
        key = (treatment, T_C, round(box_ppm, 6) if treatment == "box non" else 0.0, self.rate_mult)
        if key not in self._cache:
            self._cache[key] = softening_table(treatment, T_C, box_ppm, self.rate_mult)
        return self._cache[key]

    # ------------------------------------------------------------------ likelihood pieces
    def _logF(self, r):
        """log F on (phi, u, day) grid from r (phi, day)."""
        return np.log(FFIX + (np.exp(U)[None, :, None] - FFIX) * r[:, None, :])

    def _group_loglik(self, Y, days, r, a, b, sd, L=None):
        """Per-fruit log-likelihood on the grid: Y (n_fruit, n_days) with NaN = missing -> (n, P, U).

        Expanded so the work is one matrix product: sum_d (y - a - b L)^2 over observed days.
        """
        if L is None:
            L = self._logF(at_days(r, days)).reshape(-1, len(days))   # (G, d), G = P*U
        obs = ~np.isnan(Y)
        Y0 = np.where(obs, Y - a, 0.0)
        m = obs.astype(float)
        ss = (Y0 ** 2).sum(1)[:, None] - 2 * b * (Y0 @ L.T) + b * b * (m @ (L ** 2).T)
        ll = -0.5 * ss / sd ** 2 - m.sum(1)[:, None] * (math.log(sd) + 0.5 * math.log(2 * math.pi))
        return ll.reshape(len(Y), len(PHI), len(U))

    def _log_prior(self, mu_phi, s_phi, mu_u, s_u):
        lp = (-0.5 * ((PHI - mu_phi) / s_phi) ** 2)[:, None] + (-0.5 * ((U - mu_u) / s_u) ** 2)[None, :]
        return lp - logsumexp(lp)

    def fit(self, groups, box_levels=BOX_LEVELS, iters=150, tol=1e-6):
        """Exact marginal likelihood by EM over the (logit fclim0, log F0) grid, per closed-box level.

        E-step: each fruit's posterior on the grid. M-step: weighted least squares for (a, b, sd);
        weighted moments for the two population normals. The closed-box level is chosen from a fixed
        candidate set by marginal likelihood.
        """
        has_box = any(g["treatment"] == "box non" for g in groups)
        best = None
        for box in (box_levels if has_box else [0.0]):
            L = [self._logF(at_days(self.table(g["treatment"], g["T_C"], box), g["days"])).reshape(-1, len(g["days"]))
                 for g in groups]
            # start: a, b from regressing readings on the population-average log F
            Lbar = np.concatenate([np.repeat(l.mean(0)[None], len(g["Y"]), 0) for l, g in zip(L, groups)])
            Yall = np.concatenate([g["Y"] for g in groups])
            ok = ~np.isnan(Yall)
            bb, aa = np.polyfit(Lbar[ok], Yall[ok], 1)
            th = dict(a=aa, b=bb, sd=float(np.nanstd(Yall)) / 2, mp=-1.0, sp=1.5, mu=float(np.mean(U)), su=0.5)
            prev = -np.inf
            for it in range(iters):
                lp = self._log_prior(th["mp"], th["sp"], th["mu"], th["su"]).ravel()
                S = np.zeros((2, 2)); rhs = np.zeros(2); ssq_terms = []; nobs = 0; tot = 0.0
                wsum = np.zeros(len(lp)); n_fruit = 0
                stats = []
                for l, g in zip(L, groups):
                    ll = self._group_loglik(g["Y"], g["days"], None, th["a"], th["b"], th["sd"], L=l).reshape(len(g["Y"]), -1)
                    post = ll + lp[None]
                    norm = logsumexp(post, axis=1, keepdims=True)
                    tot += norm.sum()
                    w = np.exp(post - norm)                                  # (n, G)
                    wsum += w.sum(0); n_fruit += len(w)
                    m = (~np.isnan(g["Y"])).astype(float)
                    Y0 = np.where(m > 0, g["Y"], 0.0)
                    EL, EL2 = w @ l, w @ (l ** 2)                            # (n, d)
                    S += np.array([[m.sum(), (m * EL).sum()], [(m * EL).sum(), (m * EL2).sum()]])
                    rhs += np.array([(m * Y0).sum(), (m * Y0 * EL).sum()])
                    stats.append((m, Y0, EL, EL2))
                    nobs += m.sum()
                th["a"], th["b"] = np.linalg.solve(S, rhs)
                sse = sum(((m * (Y0 - th["a"]) ** 2) - 2 * th["b"] * m * (Y0 - th["a"]) * EL + th["b"] ** 2 * m * EL2).sum()
                          for m, Y0, EL, EL2 in stats)
                th["sd"] = math.sqrt(max(sse / nobs, 1e-6))
                q = (wsum / n_fruit).reshape(len(PHI), len(U))
                pp, pu = q.sum(1), q.sum(0)
                th["mp"] = float(pp @ PHI); th["sp"] = max(math.sqrt(float(pp @ (PHI - th["mp"]) ** 2)), 0.1)
                th["mu"] = float(pu @ U); th["su"] = max(math.sqrt(float(pu @ (U - th["mu"]) ** 2)), 0.05)
                if tot - prev < tol * abs(tot):
                    break
                prev = tot
            if best is None or tot > best[0]:
                best = (tot, th, box, it + 1)
        tot, th, self.box_ppm, self.em_iters = best
        self.nll = -tot
        self.theta = np.array([th["a"], th["b"], math.log(th["sd"]), th["mp"], math.log(th["sp"]), th["mu"], math.log(th["su"])])
        return self

    def params(self):
        a, b, lsd, mu_phi, lsp, mu_u, lsu = self.theta
        return dict(a=a, b=b, sd=math.exp(lsd), mu_logit_fclim0=mu_phi, sd_logit_fclim0=math.exp(lsp),
                    mu_logF0=mu_u, sd_logF0=math.exp(lsu), box_ppm=self.box_ppm, rate_mult=self.rate_mult,
                    neg_marginal_loglik=self.nll)

    def forecast(self, treatment, T_C, Y_known, days_known, days_target, rng=None, n_draw=400):
        """Posterior predictive for each fruit: median and 80% interval of frequency at days_target."""
        a, b, lsd, mu_phi, lsp, mu_u, lsu = self.theta
        sd = math.exp(lsd)
        r = self.table(treatment, T_C, self.box_ppm)
        lp = self._log_prior(mu_phi, math.exp(lsp), mu_u, math.exp(lsu))
        post = self._group_loglik(Y_known, days_known, r, a, b, sd) + lp[None]
        post = np.exp(post - logsumexp(post, axis=(1, 2), keepdims=True))           # (n, P, U)
        mean_t = a + b * self._logF(at_days(r, days_target))                        # (P, U, d)
        rng = rng or np.random.default_rng(0)
        flat_mean = mean_t.reshape(-1, mean_t.shape[-1])
        med, lo, hi, mu = [], [], [], []
        for w in post.reshape(len(post), -1):
            pick = rng.choice(len(w), size=n_draw, p=w)
            draws = flat_mean[pick] + sd * rng.standard_normal((n_draw, flat_mean.shape[1]))
            mu.append(w @ flat_mean)
            med.append(np.median(draws, 0)); lo.append(np.quantile(draws, 0.1, 0)); hi.append(np.quantile(draws, 0.9, 0))
        return dict(mean=np.array(mu), median=np.array(med), lo80=np.array(lo), hi80=np.array(hi))


# =============================================================================================
# Amendment 1 (protocol.json): per-fruit (logit fclim0, log Esoft0) with the per-fruit frequency
# offset integrated analytically. Kinetics remain the published equations (M.rhs).
# =============================================================================================

E0 = np.geomspace(0.05, 50.0, 20)          # initial active softening enzyme, % of the pool
LOGE0 = np.log(E0)


def softening_table_e0(treatment, T_C, box_ppm=0.0, rate_mult=1.0):
    """r(t) on DAY_GRID for every (fclim0, Esoft0) pair: shape (len(PHI)*len(E0), len(DAY_GRID))."""
    T = T_C + 273.15
    rates = tuple(rate_mult * k if i else k for i, k in enumerate(M.rates_at(T, M.PUBLISHED)))
    chamber = chamber_profile(treatment, T_C, box_ppm)
    out = np.empty((len(PHI), len(E0), len(DAY_GRID)))
    for i, phi in enumerate(PHI):
        for j, e0 in enumerate(E0):
            y0 = list(M.initial_state(rates[0]))
            y0[1] = 1.0 / (1.0 + math.exp(-phi))
            y0[2], y0[3] = e0, 100.0 - e0
            sol = solve_ivp(lambda t, y: M.rhs(y, chamber(t), M.PUBLISHED[0], rates), (0.0, DAY_GRID[-1]), y0,
                            t_eval=DAY_GRID, method="LSODA", rtol=1e-7, atol=M.STATE_ATOL, max_step=0.1)
            if not sol.success:
                raise RuntimeError(sol.message)
            out[i, j] = (sol.y[4] - FFIX) / (y0[4] - FFIX)
    return np.clip(out, 0.0, 1.0).reshape(len(PHI) * len(E0), len(DAY_GRID))


TABLE_DIR = D.HERE / "artifacts" / "tables"
# Inference grid: every second maturity and every second enzyme level of the cached tables
# (33 x 10 = 330 points; logit fclim0 step 0.4, Esoft0 ratio about 2.1 between levels).
PHI_IDX, E0_IDX = np.arange(0, len(PHI), 2), np.arange(0, len(E0), 2)
PHI_S, LOGE0_S = PHI[PHI_IDX], LOGE0[E0_IDX]
SUB = (PHI_IDX[:, None] * len(E0) + E0_IDX[None, :]).ravel()


def cached_table_e0(treatment, T_C, box_ppm, rate_mult):
    """Disk cache: tables depend only on condition and kinetics, never on fruit data."""
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    path = TABLE_DIR / f"e0_{treatment.replace(' ', '_')}_{T_C:g}C_box{box_ppm:g}_rate{rate_mult:g}.npy"
    if path.exists():
        return np.load(path)
    t = softening_table_e0(treatment, T_C, box_ppm, rate_mult)
    np.save(path, t)
    return t


class MechanisticE0:
    """freq_it = c_i + b * log(rho + (1 - rho) r_t(fclim0_i, Esoft0_i)) + noise,
    c_i ~ N(mu_c, tau^2) integrated analytically; (logit fclim0, log Esoft0) on a grid with normal priors."""

    NAMES = ["mu_c", "log_tau", "b", "log_sd", "logit_rho", "mu_phi", "log_s_phi", "mu_e", "log_s_e"]

    def __init__(self, rate_mult=1.0):
        self.rate_mult = rate_mult
        self._cache = {}

    def table(self, treatment, T_C, box_ppm=0.0):
        key = (treatment, T_C, round(box_ppm, 6) if treatment == "box non" else 0.0, self.rate_mult)
        if key not in self._cache:
            self._cache[key] = cached_table_e0(*key)[SUB]
        return self._cache[key]

    @staticmethod
    def _H(r_days, rho):
        return np.log(rho + (1.0 - rho) * r_days)                     # (G, d), 0 at day 0

    def _log_prior(self, th):
        lp = (-0.5 * ((PHI_S - th[5]) / math.exp(th[6])) ** 2)[:, None] + (-0.5 * ((LOGE0_S - th[7]) / math.exp(th[8])) ** 2)[None, :]
        lp = lp.ravel()
        return lp - logsumexp(lp)

    def _loglik(self, Y, H, th):
        """(n, G) log marginal likelihood of each fruit's observed readings at each grid point."""
        mu_c, tau, b, sd = th[0], math.exp(th[1]), th[2], math.exp(th[3])
        m = (~np.isnan(Y)).astype(float)
        Z = np.where(m > 0, Y - mu_c, 0.0)
        n = m.sum(1)[:, None]
        zz = (Z ** 2).sum(1)[:, None]
        zh, hh, sh, sz = Z @ H.T, m @ (H ** 2).T, m @ H.T, Z.sum(1)[:, None]
        ee = zz - 2 * b * zh + b * b * hh
        se = sz - b * sh
        s2, t2 = sd * sd, tau * tau
        quad = ee / s2 - t2 * se ** 2 / (s2 * (s2 + n * t2))
        logdet = (n - 1) * math.log(s2) + np.log(s2 + n * t2)
        return -0.5 * (quad + logdet + n * math.log(2 * math.pi))

    def fit(self, groups, box_levels=(0.0, 0.3, 3.0, 30.0), x0=None, maxiter=200):
        """Exact marginal likelihood (grid quadrature, analytic per-fruit offset), L-BFGS-B.
        Box levels are tried in order, each warm-started from the previous solution."""
        from scipy.optimize import minimize as _min
        has_box = any(g["treatment"] == "box non" for g in groups)
        Yall = np.concatenate([g["Y"] for g in groups])
        best = None
        start = x0 if x0 is not None else np.array(
            [np.nanmean(Yall[:, 0]), math.log(150.0), 300.0, math.log(100.0), -3.0,
             -1.0, math.log(1.5), math.log(1.0), math.log(1.5)])
        bounds = [(None, None), (0, 8), (1.0, 5000.0), (0, 7), (-9, 3), (-9, 4), (-3, 2),
                  (math.log(0.05), math.log(50)), (-3, 2)]
        for box in (box_levels if has_box else [0.0]):
            R = [at_days(self.table(g["treatment"], g["T_C"], box), g["days"]) for g in groups]

            def negll(th):
                rho = 1.0 / (1.0 + math.exp(-th[4]))
                lp = self._log_prior(th)
                tot = 0.0
                for g, r in zip(groups, R):
                    tot += logsumexp(self._loglik(g["Y"], self._H(r, rho), th) + lp[None], axis=1).sum()
                return -tot if np.isfinite(tot) else 1e15

            res = _min(negll, start, method="L-BFGS-B", bounds=bounds, options=dict(maxiter=maxiter))
            start = res.x
            if best is None or res.fun < best[0]:
                best = (res.fun, res.x, box)
        self.nll, self.theta, self.box_ppm = best
        return self

    def params(self):
        th = self.theta
        return dict(mu_c=th[0], tau=math.exp(th[1]), b=th[2], sd=math.exp(th[3]), rho=1 / (1 + math.exp(-th[4])),
                    mu_logit_fclim0=th[5], sd_logit_fclim0=math.exp(th[6]), mu_log_Esoft0=th[7],
                    sd_log_Esoft0=math.exp(th[8]), box_ppm=self.box_ppm, rate_mult=self.rate_mult,
                    neg_marginal_loglik=self.nll)

    def forecast(self, treatment, T_C, Y_known, days_known, days_target, rng=None, n_draw=400):
        th = self.theta
        mu_c, tau, b, sd = th[0], math.exp(th[1]), th[2], math.exp(th[3])
        rho = 1.0 / (1.0 + math.exp(-th[4]))
        r = self.table(treatment, T_C, self.box_ppm)
        Hk, Ht = self._H(at_days(r, days_known), rho), self._H(at_days(r, days_target), rho)
        logw = self._loglik(Y_known, Hk, th) + self._log_prior(th)[None]
        w = np.exp(logw - logsumexp(logw, axis=1, keepdims=True))      # (n, G)
        m = (~np.isnan(Y_known)).astype(float)
        Yk = np.where(m > 0, Y_known, 0.0)
        prec = 1 / tau ** 2 + m.sum(1)[:, None] / sd ** 2                # (n, 1)
        cmean = (mu_c / tau ** 2 + (Yk @ np.ones((Yk.shape[1], 1)) - b * (m @ Hk.T)) / sd ** 2) / prec   # (n, G)
        rng = rng or np.random.default_rng(0)
        out = {k: np.empty((len(Y_known), len(days_target))) for k in ("mean", "median", "lo80", "hi80")}
        for i in range(len(Y_known)):
            mean_g = cmean[i][:, None] + b * Ht                          # (G, d)
            out["mean"][i] = w[i] @ mean_g
            pick = rng.choice(len(w[i]), size=n_draw, p=w[i])
            draws = mean_g[pick] + math.sqrt(sd ** 2 + 1 / prec[i, 0]) * rng.standard_normal((n_draw, len(days_target)))
            out["median"][i] = np.median(draws, 0)
            out["lo80"][i], out["hi80"][i] = np.quantile(draws, 0.1, 0), np.quantile(draws, 0.9, 0)
        return out
