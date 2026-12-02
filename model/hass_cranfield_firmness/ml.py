"""Pure-ML and naive forecasters (protocol 'models'), numpy/scipy only.

Each model maps (first k readings, target day, treatment) -> frequency at the target day.
"""
from __future__ import annotations

import sys

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize

import data as D

sys.path.insert(0, str(D.ROOT / "model" / "ml_calibration"))

TREAT_ORDER = D.TREATMENTS
SPAIN_DAYS = np.array([0.0, 2.0, 3.0, 4.0, 6.0])


def design(known, days_known, target_day, treatment):
    """Feature row(s). known: (n, k) readings; returns (n, p)."""
    known = np.atleast_2d(known)
    n, k = known.shape
    oh = np.zeros((n, len(TREAT_ORDER)))
    oh[:, TREAT_ORDER.index(treatment)] = 1.0
    gap = np.full((n, 1), target_day - days_known[-1])
    return np.hstack([known, known[:, -1:] * gap, gap, gap ** 2, oh])


def training_rows(W, days, k):
    """From a wide (fruit x day) frame, make (X, y, fruit_index) rows for every later day."""
    X, y, idx = [], [], []
    treat = W.index.get_level_values("treatment")
    Y = W.to_numpy(float)
    for j in range(k, len(days)):
        ok = ~np.isnan(Y[:, j]) & ~np.isnan(Y[:, :k]).any(1)
        for t in set(treat[ok]):
            sel = ok & (treat == t)
            X.append(design(Y[sel, :k], days[:k], days[j], t))
            y.append(Y[sel, j])
            idx.append(np.flatnonzero(sel))
    return np.vstack(X), np.concatenate(y), np.concatenate(idx)


class Ridge:
    def fit(self, X, y, groups, lambdas=10.0 ** np.arange(-3, 4), seed=0):
        self.m, self.s = X.mean(0), X.std(0) + 1e-9
        Z = (X - self.m) / self.s
        rng = np.random.default_rng(seed)
        ug = np.unique(groups)
        fold_of = dict(zip(ug, rng.permutation(len(ug)) % 5))
        f = np.array([fold_of[g] for g in groups])
        best = None
        for lam in lambdas:
            err = 0.0
            for v in range(5):
                tr = f != v
                w = self._solve(Z[tr], y[tr], lam)
                err += np.abs(Z[~tr] @ w[1:] + w[0] - y[~tr]).sum()
            if best is None or err < best[0]:
                best = (err, lam)
        self.lam = best[1]
        self.w = self._solve(Z, y, self.lam)
        self.resid_sd = float(np.std(Z @ self.w[1:] + self.w[0] - y))
        return self

    @staticmethod
    def _solve(Z, y, lam):
        A = np.hstack([np.ones((len(Z), 1)), Z])
        P = lam * np.eye(A.shape[1]); P[0, 0] = 0
        return np.linalg.solve(A.T @ A + P, A.T @ y)

    def predict(self, X):
        mu = ((X - self.m) / self.s) @ self.w[1:] + self.w[0]
        return mu, np.full(len(mu), self.resid_sd)


class GP:
    """ARD-RBF GP; hyperparameters on a random subset (<= 400 rows, 2 restarts), prediction from <= 2000 rows."""

    def fit(self, X, y, groups=None, seed=0, n_hyper=400, n_fit=2000):
        rng = np.random.default_rng(seed)
        self.m, self.s = X.mean(0), X.std(0) + 1e-9
        self.my = y.mean()
        Z, yc = (X - self.m) / self.s, y - self.my
        sub = rng.choice(len(Z), min(n_hyper, len(Z)), replace=False)
        p = Z.shape[1]
        best = None
        for _ in range(2):
            x0 = np.r_[rng.normal(0.5, 0.5, p), np.log(yc.std()), np.log(0.3 * yc.std())]
            res = minimize(self._nlml, x0, args=(Z[sub], yc[sub]), method="L-BFGS-B",
                           bounds=[(-3, 5)] * p + [(-2, 9), (-2, 9)], options=dict(maxiter=80))
            if best is None or res.fun < best.fun:
                best = res
        self.h = best.x
        keep = rng.choice(len(Z), min(n_fit, len(Z)), replace=False)
        self.Z, self.yc = Z[keep], yc[keep]
        K = self._k(self.Z, self.Z) + np.exp(2 * self.h[-1]) * np.eye(len(self.Z))
        self.cf = cho_factor(K + 1e-8 * np.eye(len(K)))
        self.alpha = cho_solve(self.cf, self.yc)
        return self

    def _k(self, A, B, h=None):
        h = self.h if h is None else h
        p = A.shape[1]
        d = ((A[:, None, :] - B[None, :, :]) / np.exp(h[:p])) ** 2
        return np.exp(2 * h[p]) * np.exp(-0.5 * d.sum(-1))

    def _nlml(self, h, Z, y):
        K = self._k(Z, Z, h) + (np.exp(2 * h[-1]) + 1e-8) * np.eye(len(Z))
        try:
            cf = cho_factor(K)
        except np.linalg.LinAlgError:
            return 1e12
        a = cho_solve(cf, y)
        return 0.5 * y @ a + np.log(np.diag(cf[0])).sum()

    def predict(self, X):
        Zs = (X - self.m) / self.s
        Ks = self._k(Zs, self.Z)
        mu = Ks @ self.alpha + self.my
        v = cho_solve(self.cf, Ks.T)
        var = np.exp(2 * self.h[-2]) - (Ks * v.T).sum(1) + np.exp(2 * self.h[-1])
        return mu, np.sqrt(np.maximum(var, 1e-9))


class MLPEnsemble:
    """Five small tanh MLPs (2 x 32), Adam, early stopping on an inner fruit-grouped split."""

    def fit(self, X, y, groups, seed=0, epochs=300):
        from emulator import MLP
        # drop constant columns (e.g. the held-out treatment's indicator in leave-one-treatment-out):
        # the reused MLP standardises by column SD, so a zero-SD column would give NaN
        self.keep = X.std(0) > 0
        X = X[:, self.keep]
        rng = np.random.default_rng(seed)
        ug = np.unique(groups)
        val_groups = set(rng.choice(ug, max(1, len(ug) // 5), replace=False))
        val = np.array([g in val_groups for g in groups])
        self.nets = []
        self.retries = 0
        for i in range(5):
            lr = 3e-3
            for attempt in range(4):
                net = MLP([X.shape[1], 32, 32, 1], seed=seed + i + 100 * attempt)
                try:
                    # targets in kHz: the reused MLP caps outputs at log(300.1), far above any kHz value
                    net.fit(X[~val], y[~val, None] / 1e3, X[val], y[val, None] / 1e3, epochs=epochs, batch=64,
                            lr=lr, seed=seed + i + 100 * attempt, log=lambda *_: None)
                    break
                except TypeError:          # training diverged to NaN, so no best epoch was recorded
                    self.retries += 1
                    lr /= 3
            else:
                raise RuntimeError("MLP training diverged at every learning rate tried.")
            self.nets.append(net)
        pv = 1e3 * np.mean([n.predict(X[val])[:, 0] for n in self.nets], 0)
        self.resid_sd = float(np.std(pv - y[val]))
        return self

    def predict(self, X):
        X = X[:, self.keep]
        preds = 1e3 * np.array([n.predict(X)[:, 0] for n in self.nets])
        return preds.mean(0), np.sqrt(preds.var(0) + self.resid_sd ** 2)


def population_mean(W_train, days, known, days_known, target_days, treatment):
    """Training mean trajectory of the treatment, shifted to the fruit's last known reading."""
    T = W_train.xs(treatment, level="treatment") if treatment in W_train.index.get_level_values("treatment") \
        else W_train
    mean = T.mean(0)
    curve = np.interp(np.r_[days_known, target_days], days, mean.to_numpy(float))
    shift = known[:, -1:] - curve[len(days_known) - 1]
    return curve[None, len(days_known):] + shift


def persistence(known, n_target):
    return np.repeat(known[:, -1:], n_target, 1)
