"""Pure machine-learning and naive baselines on the same folds (no mechanism inside)."""
from __future__ import annotations

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize

import common as C


def _gp_features(series, idx):
    t = series["rel_days"][idx]
    return np.column_stack([t, np.full(len(t), series["temperature_C"]),
                            np.full(len(t), C.log_y(series["y"][0]))])


class GP:
    """Zero-mean-after-centering GP, ARD squared-exponential kernel plus white noise.

    Hyperparameters (3 length-scales, signal SD, noise SD) maximise the log marginal
    likelihood of the training rows only, from several starts.
    """

    def fit(self, X, y, seed=0):
        self.mx, self.sx = X.mean(0), X.std(0) + 1e-9
        self.my = y.mean()
        self.X, self.y = (X - self.mx) / self.sx, y - self.my
        rng = np.random.default_rng(seed)
        best = None
        for _ in range(8):
            x0 = np.r_[rng.normal(0, 0.7, 3), np.log(self.y.std() + 1e-3), np.log(0.3)]
            res = minimize(self._nlml, x0, method="L-BFGS-B",
                           bounds=[(-3, 4)] * 3 + [(-4, 3), (-5, 1)])
            if best is None or res.fun < best.fun:
                best = res
        self.h = best.x
        K = self._k(self.X, self.X) + np.exp(2 * self.h[4]) * np.eye(len(self.X))
        self.cf = cho_factor(K + 1e-9 * np.eye(len(K)))
        self.alpha = cho_solve(self.cf, self.y)
        return self

    def _k(self, A, B, h=None):
        h = self.h if h is None else h
        ls = np.exp(h[:3])
        d = ((A[:, None, :] - B[None, :, :]) / ls) ** 2
        return np.exp(2 * h[3]) * np.exp(-0.5 * d.sum(-1))

    def _nlml(self, h):
        K = self._k(self.X, self.X, h) + (np.exp(2 * h[4]) + 1e-8) * np.eye(len(self.X))
        try:
            cf = cho_factor(K)
        except np.linalg.LinAlgError:
            return 1e10
        a = cho_solve(cf, self.y)
        return 0.5 * self.y @ a + np.sum(np.log(np.diag(cf[0]))) + 0.5 * len(self.y) * np.log(2 * np.pi)

    def predict(self, X):
        Z = (X - self.mx) / self.sx
        Ks = self._k(Z, self.X)
        mean = Ks @ self.alpha + self.my
        v = cho_solve(self.cf, Ks.T)
        var = np.exp(2 * self.h[3]) - np.sum(Ks * v.T, axis=1) + np.exp(2 * self.h[4])
        sd = np.sqrt(np.maximum(var, 1e-12))
        return mean, sd


def gp_forecast(train_series, heldout, k, score_idx, seed=0):
    """Pooled GP trained on all readings of training series plus the held-out first k readings."""
    Xs, ys = [], []
    for s in train_series:
        idx = np.arange(len(s["y"]))
        Xs.append(_gp_features(s, idx))
        ys.append(C.log_y(s["y"][idx]))
    known = np.arange(min(k, len(heldout["y"])))
    Xs.append(_gp_features(heldout, known))
    ys.append(C.log_y(heldout["y"][known]))
    gp = GP().fit(np.vstack(Xs), np.concatenate(ys), seed=seed)
    mean, sd = gp.predict(_gp_features(heldout, score_idx))
    z = 1.2815515655446004  # 80% central interval
    return dict(median=mean, lo80=mean - z * sd, hi80=mean + z * sd)


def persistence(heldout, k, score_idx):
    last = C.log_y(heldout["y"][min(k, len(heldout["y"])) - 1])
    m = np.full(len(score_idx), last)
    return dict(median=m, lo80=np.full_like(m, np.nan), hi80=np.full_like(m, np.nan))
