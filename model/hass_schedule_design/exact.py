"""Exact posteriors by weighting prior simulations, and the schedule search built on them."""
from __future__ import annotations

from itertools import combinations

import numpy as np

import ripening as R
from simulate import BANK

SEARCH_DRAWS = 40_000
TRIPLES = np.array(list(combinations(range(26), 3)))
QUANTILES = (0.05, 0.5, 0.95)


def load(role, k, sd=1.0):
    with np.load(BANK / (f"{role}_{k}" + ("" if sd == 1 else f"_sd{sd}") + ".npz")) as f:
        return {name: f[name] for name in f.files}


class Reference:
    """The 200,000 prior simulations of one condition. prior_sd < 1 reweights them to a narrower prior."""

    def __init__(self, k, prior_sd=1.0, sigma=None):
        bank = load("reference", k)
        self.theta, self.clean, self.sigma = bank["theta"], bank["clean"].astype(float), sigma
        self.order = np.argsort(self.theta, axis=0)
        self.sorted = np.take_along_axis(self.theta, self.order, axis=0)
        z2 = ((self.theta - R.PUBLISHED) ** 2).sum(1)
        self.log_prior = -0.5 * z2 * (1 / prior_sd ** 2 - 1)
        self.log_prior -= np.log(np.exp(self.log_prior).sum())
        self.tables = {}
        self.prior_width = self.widths(np.exp(self.log_prior))

    def table(self, n):
        if n not in self.tables:
            self.tables[n] = R.Likelihood(n, self.sigma)
        return self.tables[n]

    def quantiles(self, w):
        return np.array([R.weighted_quantiles(self.sorted[:, p], w[self.order[:, p]], QUANTILES) for p in range(4)])

    def widths(self, w):
        q = self.quantiles(w)
        return q[:, 2] - q[:, 0]

    def weights(self, reading, days):
        """Normalised posterior weights and log p(readings)."""
        days = list(days)
        logw = self.table(len(days))(((self.clean[:, days] - reading[days]) ** 2).sum(1)) + self.log_prior
        top = logw.max()
        w = np.exp(logw - top)
        return w / w.sum(), top + np.log(w.sum())

    def summarise(self, reading, true_clean, days):
        days = list(days)
        w, evidence = self.weights(reading, days)
        q = self.quantiles(w)
        hit = self.table(len(days))(((true_clean[days] - reading[days]) ** 2).sum())
        return dict(gain=float(hit - evidence), quantiles=q, width=q[:, 2] - q[:, 0], ess=float(1 / (w ** 2).sum()))


def triple_gains(k, prior_sd=1.0, sigma=None, batches=None):
    """Information gain (nats) of every three-day schedule for each search batch, shape (batches, 2600).

    With the noise SD uniform on 0.1 to 0.5, p(three readings) is (exp(-2 S) - exp(-50 S)) / S up to a constant,
    where S is the residual sum of squares, so the products over days can be shared between schedules.
    """
    bank, test = load("reference", k), load("search", k, prior_sd)
    clean = bank["clean"][:SEARCH_DRAWS]
    z2 = ((bank["theta"][:SEARCH_DRAWS] - R.PUBLISHED) ** 2).sum(1)
    prior = np.exp(-0.5 * z2 * (1 / prior_sd ** 2 - 1)).astype(np.float32)
    prior /= prior.sum()
    readings = test["readings"]
    if sigma is not None:
        readings = R.add_noise(test["clean"], np.random.default_rng([5, k, int(100 * sigma)]), sigma)
    n = len(readings) if batches is None else batches
    out = np.empty((n, len(TRIPLES)), np.float32)

    def score(s, low, high):
        if sigma is not None:
            return np.exp(-s / (2 * sigma ** 2))
        return (low - high) / (s + 1e-9)

    for m in range(n):
        sq = (clean - readings[m].astype(np.float32)) ** 2
        low, high = np.exp(-2 * sq), np.exp(-50 * sq)
        t = (test["clean"][m] - readings[m]) ** 2
        col = 0
        for a, b in combinations(range(26), 2):
            if b == 25:
                continue
            c = slice(b + 1, 26)
            s = (sq[:, a] + sq[:, b])[:, None] + sq[:, c]
            part = score(s, (low[:, a] * low[:, b])[:, None] * low[:, c], (high[:, a] * high[:, b])[:, None] * high[:, c])
            true_s = t[a] + t[b] + t[c]
            hit = score(true_s, np.exp(-2 * true_s), np.exp(-50 * true_s))
            width = 25 - b
            out[m, col:col + width] = np.log(np.maximum(hit, 1e-300)) - np.log(np.maximum(prior @ part, 1e-37))
            col += width
    return out


def grow(ref, k, start, size, batches=400):
    """Add the most informative next day until the schedule has `size` readings."""
    test = load("search", k)
    keep = slice(0, SEARCH_DRAWS)
    clean = ref.clean[keep]
    schedules = {len(start): tuple(sorted(int(d) for d in start))}
    while len(schedules) + len(start) - 1 < size:
        current = schedules[max(schedules)]
        table = ref.table(len(current) + 1)
        gains = np.full((batches, 26), np.nan)
        for m in range(batches):
            sq = (clean - test["readings"][m]) ** 2
            t = (test["clean"][m] - test["readings"][m]) ** 2
            base, true_base = sq[:, list(current)].sum(1), t[list(current)].sum()
            for d in set(range(26)) - set(current):
                logw = table(base + sq[:, d])
                top = logw.max()
                gains[m, d] = table(true_base + t[d]) - top - np.log(np.exp(logw - top).mean())
        best = int(np.nanargmax(gains.mean(0)))
        schedules[len(current) + 1] = tuple(sorted((*current, best)))
    return schedules


def fisher_schedules(k, draws=200, sd=0.3, step=0.02):
    """Best three days by Bayesian D-optimality at the published parameters and averaged over the prior."""
    T_C, supply = R.CONDITIONS[k]
    theta = np.vstack([R.PUBLISHED, R.draw_prior(draws, np.random.default_rng([6, k]))])
    J = np.stack([(R.log_reading(R.efflux(theta + step * e, T_C, supply)) -
                   R.log_reading(R.efflux(theta - step * e, T_C, supply))) / (2 * step) for e in np.eye(4)], axis=2)
    info = J[:, :, :, None] * J[:, :, None, :] / sd ** 2
    score = np.linalg.slogdet(np.eye(4) + info[:, TRIPLES].sum(2))[1]
    return (tuple(int(d) for d in TRIPLES[score[0].argmax()]),
            tuple(int(d) for d in TRIPLES[score[1:].mean(0).argmax()]))
