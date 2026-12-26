"""Pool the per-lab external-test differences across tomato cultivars (cross_cultivar_pooling_protocol).

AI-written (Claude). Input CSV columns: cultivar, lab, d (Gwanpua minus comparator, so negative favours Gwanpua),
se (0 if one series), component (primary or sensitivity), order (order in which the tests were scored).

    python scripts/pool_cultivars.py differences.csv out.json
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import logsumexp, ndtr
from scipy.stats import halfnorm

MU_SD = 0.5
TAU_LAB = 0.32245008969078987       # results/ailsa_craig_testB_step3/T22/prior_scales.json, cold, between_lab_sd_d
TAU_CULTIVAR = 0.5 * TAU_LAB
GRID = 120


def conditional(d, se, cultivar, tau_lab, tau_cultivar):
    """log p(d | taus) and the normal posterior of mu, for arrays of both standard deviations."""
    same = cultivar[:, None] == cultivar[None, :]
    noise = (tau_lab[:, None] ** 2 + se ** 2)[:, :, None] * np.eye(len(d)) + tau_cultivar[:, None, None] ** 2 * same
    by_one, by_d = np.moveaxis(np.linalg.solve(noise, np.stack([np.ones(len(d)), d], axis=1)[None]), 2, 0)
    precision = 1 / MU_SD ** 2 + by_one.sum(1)
    total = noise + MU_SD ** 2
    fit = np.linalg.solve(total, d[None, :, None])[:, :, 0] @ d
    log_evidence = -0.5 * (np.linalg.slogdet(2 * np.pi * total)[1] + fit)
    return log_evidence, by_d.sum(1) / precision, 1 / precision


def mixture_quantile(weight, mean, sd, q):
    return float(brentq(lambda x: weight @ ndtr((x - mean) / sd) - q, (mean - 9 * sd).min(), (mean + 9 * sd).max()))


def pool(d, se, cultivar, scale=1.0):
    """Posterior of the average advantage mu and of d in a new lab of a new cultivar."""
    d, se, cultivar = np.asarray(d, float), np.asarray(se, float), np.asarray(cultivar)
    p = (np.arange(GRID) + 0.5) / GRID
    lab, cult = (g.ravel() for g in np.meshgrid(halfnorm.ppf(p, scale=scale * TAU_LAB),
                                                halfnorm.ppf(p, scale=scale * TAU_CULTIVAR)))
    log_evidence, mean, var = conditional(d, se, cultivar, lab, cult)
    weight = np.exp(log_evidence - logsumexp(log_evidence))
    sd, new_sd = np.sqrt(var), np.sqrt(var + lab ** 2 + cult ** 2)
    return dict(mu_mean=float(weight @ mean), mu_ci95=[mixture_quantile(weight, mean, sd, q) for q in (0.025, 0.975)],
                p_mu_negative=float(weight @ ndtr(-mean / sd)),
                new_lab_pi95=[mixture_quantile(weight, mean, new_sd, q) for q in (0.025, 0.975)],
                p_new_lab_negative=float(weight @ ndtr(-mean / new_sd)))


def sign_flip(d):
    """Exact one-sided p value for a mean below zero over all 2^G sign patterns."""
    size = np.abs(np.asarray(d, float))
    patterns = 1 - 2 * ((np.arange(2 ** len(size))[:, None] >> np.arange(len(size))) & 1)
    return float((patterns @ size <= np.sum(d) + 1e-12).mean())


def e_values(d, order):
    """Running betting e-value after each scored test."""
    factor = 1 - 0.5 * np.sign(np.asarray(d, float))
    order = np.asarray(order)
    return {int(o): float(factor[order <= o].prod()) for o in np.unique(order)}


def report(table):
    primary = table[table.component == "primary"]
    sets = {"primary": primary, "with sensitivity components": table,
            "repeated labs dropped": primary.sort_values("order", kind="stable").drop_duplicates("lab")}
    out = {}
    for name, t in sets.items():
        out[name] = dict(cultivars=int(t.cultivar.nunique()), labs=len(t), sign_flip_p=sign_flip(t.d),
                         e_value=e_values(t.d, t.order),
                         pooled={f"{s}x": pool(t.d, t.se, t.cultivar, s) for s in (0.5, 1, 2)})
    return out


if __name__ == "__main__":
    result = report(pd.read_csv(sys.argv[1]))
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
