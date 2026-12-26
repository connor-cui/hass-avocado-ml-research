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


class FastTable:
    """Likelihood on its uniform grid, by direct lookup in single precision."""

    def __init__(self, n_readings, sigma):
        exact = R.Likelihood(n_readings, sigma)
        self.per_unit = np.float32((len(exact.x) - 1) / exact.x[-1])
        self.y = exact.y.astype(np.float32)
        self.rise = np.append(np.diff(self.y), 0).astype(np.float32)

    def __call__(self, rss):
        x = np.log1p(np.asarray(rss, np.float32) * 100) * self.per_unit
        i = np.minimum(x.astype(np.int32), len(self.y) - 1)
        return self.y[i] + (x - i) * self.rise[i]


class Reference:
    """The 200,000 prior simulations of one condition. prior_sd < 1 reweights them to a narrower prior.

    Quantiles come from 3,000 equal bins across the prior's 6-unit range, so they are good to about 0.002.
    """

    BINS = 3000

    def __init__(self, k, prior_sd=1.0, sigma=None):
        bank = load("reference", k)
        self.clean, self.sigma = np.ascontiguousarray(bank["clean"].T, np.float32), sigma
        offset = bank["theta"] - R.PUBLISHED
        self.bin = np.clip((offset.T + 3) / 6 * self.BINS, 0, self.BINS - 1).astype(np.intp)
        self.log_prior = -0.5 * (offset ** 2).sum(1) * (1 / prior_sd ** 2 - 1)
        self.log_prior = (self.log_prior - np.log(np.exp(self.log_prior).sum())).astype(np.float32)
        self.tables = {}
        self.prior_width = self.widths(np.exp(self.log_prior))

    def table(self, n):
        if n not in self.tables:
            self.tables[n] = FastTable(n, self.sigma)
        return self.tables[n]

    def quantiles(self, w):
        out = np.empty((4, 3))
        edges = np.arange(self.BINS + 1) / self.BINS * 6 - 3
        for p in range(4):
            c = np.concatenate([[0], np.cumsum(np.bincount(self.bin[p], w, self.BINS))])
            out[p] = R.PUBLISHED[p] + np.interp(np.array(QUANTILES) * c[-1], c, edges)
        return out

    def widths(self, w):
        q = self.quantiles(w)
        return q[:, 2] - q[:, 0]

    def weights(self, reading, days):
        """Normalised posterior weights and log p(readings)."""
        rss = np.zeros(self.clean.shape[1], np.float32)
        for d in days:
            gap = self.clean[d] - np.float32(reading[d])
            rss += gap * gap
        logw = self.table(len(days))(rss) + self.log_prior
        top = logw.max()
        w = np.exp(logw - top)
        total = w.sum(dtype=float)
        return w / total, float(top) + np.log(total)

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
    clean = ref.clean[:, :SEARCH_DRAWS]
    schedules = {len(start): tuple(sorted(int(d) for d in start))}
    while len(schedules) + len(start) - 1 < size:
        current = schedules[max(schedules)]
        table = ref.table(len(current) + 1)
        gains = np.full((batches, 26), np.nan)
        for m in range(batches):
            sq = (clean - test["readings"][m].astype(np.float32)[:, None]) ** 2
            t = (test["clean"][m] - test["readings"][m]) ** 2
            base, true_base = sq[list(current)].sum(0), t[list(current)].sum()
            for d in set(range(26)) - set(current):
                logw = table(base + sq[d])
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
