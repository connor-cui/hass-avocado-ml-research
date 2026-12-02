"""Study 1 (protocol.json): universal differential equation for Hass softening (Cranfield data).

Gwanpua firmness branch: dphi/dt = -r(t) phi with phi = (F - Ffix)/(F0 - Ffix). The published model sets
r = kF * Esoft(t). Here r(t) = softplus(NN(x(t))) where x(t) are published-mechanism states (softening
enzyme, internal ethylene, climacteric fraction), Arrhenius thermal time and chamber ethylene. Because r
does not depend on phi, phi(t) = exp(-integral_0^t r) exactly; the integral is taken on a 0.05-day grid
(trapezoid) and differentiated by PyTorch autograd. Run with .venv_dl:  python study1_ude.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CRAN = ROOT / "model" / "hass_cranfield_firmness"
sys.path.insert(0, str(CRAN))
import v2 as V2  # noqa: E402  (fruit-level Spain data, same folds; patches only GP and the grid)
import data as CD  # noqa: E402
sys.path.insert(0, str(ROOT / "model" / "Hass Avocado ML" / "step_2"))
import mechanism as M  # noqa: E402

torch.set_num_threads(4)
OUT = HERE / "results_study1"
DT, TMAX = 0.05, 12.0
GRID = np.round(np.arange(0.0, TMAX + 1e-9, DT), 4)
SPAIN_DAYS = np.array([0.0, 2.0, 3.0, 4.0, 6.0])
CHILE_DAYS = np.array([0.0, 1.0, 3.0, 5.0, 7.0, 9.0, 11.0])
EA, TREF, R = 66.7e3, 293.15, 8.314
SEED = 20261130


def covariates(treatment, T_C):
    """Published 8-state model states on GRID for this condition -> features (len(GRID), 5)."""
    T = T_C + 273.15
    ppm = (lambda t: 100.0 if t < 1.0 else 0.0) if treatment == "ethyl" else (lambda t: 0.0)
    to_mol = lambda p: p * 1e-6 * 101325 / (R * T)
    states, _ = M.simulate(GRID[1:], T, lambda t: to_mol(ppm(t)), M.PUBLISHED)
    s0 = np.array(M.initial_state(M.rates_at(T, M.PUBLISHED)[0]))[:, None]
    st = np.hstack([s0, states])
    esoft, c2h4, fclim = st[2] / 100.0, np.log10(np.maximum(st[0], 1e-12)), st[1]
    tau = GRID * math.exp(-(EA / R) * (1 / T - 1 / TREF))
    chamber = np.array([ppm(t) for t in GRID]) / 100.0
    return np.column_stack([esoft, c2h4, fclim, tau, chamber])


class UDE(torch.nn.Module):
    def __init__(self, n_in=5, width=16, seed=0):
        super().__init__()
        torch.manual_seed(seed)
        self.net = torch.nn.Sequential(torch.nn.Linear(n_in, width), torch.nn.Tanh(),
                                       torch.nn.Linear(width, width), torch.nn.Tanh(), torch.nn.Linear(width, 1))
        self.a = torch.nn.Parameter(torch.tensor(0.0))
        self.lam = torch.nn.Parameter(torch.tensor(1.0))
        self.logb = torch.nn.Parameter(torch.tensor(math.log(500.0)))
        self.rho_logit = torch.nn.Parameter(torch.tensor(-2.0))

    def rate(self, X):
        return torch.nn.functional.softplus(self.net(X)).squeeze(-1)

    def log_phi(self, X):
        r = self.rate(X)
        cum = torch.cat([torch.zeros(1), torch.cumsum(0.5 * (r[1:] + r[:-1]) * DT, 0)])
        return -cum

    def predict(self, y0, X, days, scale):
        lp = self.log_phi(X)
        idx = torch.as_tensor(np.searchsorted(GRID, days - 1e-9))
        phi = torch.exp(lp[idx])
        rho = torch.sigmoid(self.rho_logit)
        return (self.a * scale + self.lam * y0[:, None]
                + torch.exp(self.logb) * torch.log(rho + (1 - rho) * phi)[None, :])


def standardiser(Xs):
    allx = np.vstack(Xs)
    m, s = allx.mean(0), allx.std(0) + 1e-9
    return m, s


def fit(conds, W, days, wd, seed=0, steps=3000):
    """conds: {treatment: X (np)}; W: wide frame (fruit x day) of training fruit."""
    model = UDE(seed=seed)
    opt = torch.optim.Adam([{"params": model.net.parameters(), "weight_decay": wd},
                            {"params": [model.a, model.lam, model.logb, model.rho_logit], "weight_decay": 0.0}], lr=1e-2)
    scale = float(np.nanmean(W.to_numpy()[:, 0]))
    groups = []
    for t, g in W.groupby(level="treatment"):
        Y = torch.as_tensor(g.to_numpy(float))
        groups.append((torch.as_tensor(conds[t], dtype=torch.float64).float(), Y.float()))
    for _ in range(steps):
        opt.zero_grad()
        loss = 0.0
        n = 0
        for X, Y in groups:
            pred = model.predict(Y[:, 0], X, days[1:], scale)
            target = Y[:, 1:]
            mask = ~torch.isnan(target)
            loss = loss + ((pred - torch.nan_to_num(target)) ** 2 * mask).sum()
            n += mask.sum()
        (loss / n).backward()
        opt.step()
    model.scale = scale
    return model


def mae(model, conds, W, days):
    out = []
    with torch.no_grad():
        for t, g in W.groupby(level="treatment"):
            Y = g.to_numpy(float)
            pred = model.predict(torch.as_tensor(Y[:, 0]).float(), torch.as_tensor(conds[t]).float(), days[1:], model.scale).numpy()
            err = np.abs(pred - Y[:, 1:])
            out += list(np.nanmean(err, axis=1))
    return float(np.mean(out)), out


def cond_features(T_C, treatments, m, s):
    return {t: ((covariates(t, T_C) - m) / s).astype(np.float32) for t in treatments}


def stlsq(F, r, names, thr):
    """Sequential thresholded least squares (SINDy) of rate r on library F."""
    coef = np.linalg.lstsq(F, r, rcond=None)[0]
    for _ in range(10):
        small = np.abs(coef) < thr
        coef[small] = 0.0
        big = ~small
        if big.sum() == 0:
            break
        coef[big] = np.linalg.lstsq(F[:, big], r, rcond=None)[0]
    return {n: float(c) for n, c in zip(names, coef) if c != 0.0}, coef


def library(raw):
    esoft, logc, fclim, tau, ch = raw.T
    cols = [np.ones_like(tau), esoft, esoft ** 2, logc, fclim, tau, np.exp(-tau), esoft * tau]
    return np.column_stack(cols), ["1", "Esoft", "Esoft^2", "log10C2H4", "fclim", "tau", "exp(-tau)", "Esoft*tau"]


class LawModel(UDE):
    """Closed-form softening law r = softplus(F(x) @ c) on the selected library terms (raw features)."""

    def __init__(self, keep, seed=0):
        super().__init__(seed=seed)
        self.keep = keep
        self.c = torch.nn.Parameter(torch.zeros(int(np.sum(keep))))

    def rate(self, Fsel):
        return torch.nn.functional.softplus(Fsel @ self.c)


def fit_law(lib_conds, W, days, keep, seed=0, steps=3000):
    model = LawModel(keep, seed=seed)
    opt = torch.optim.Adam([model.c, model.a, model.lam, model.logb, model.rho_logit], lr=1e-2)
    scale = float(np.nanmean(W.to_numpy()[:, 0]))
    groups = [(torch.as_tensor(lib_conds[t]).float(), torch.as_tensor(g.to_numpy(float)).float())
              for t, g in W.groupby(level="treatment")]
    for _ in range(steps):
        opt.zero_grad()
        loss, n = 0.0, 0
        for X, Y in groups:
            pred = model.predict(Y[:, 0], X, days[1:], scale)
            target = Y[:, 1:]
            mask = ~torch.isnan(target)
            loss = loss + ((pred - torch.nan_to_num(target)) ** 2 * mask).sum()
            n += mask.sum()
        (loss / n).backward()
        opt.step()
    model.scale = scale
    return model


def main():
    OUT.mkdir(exist_ok=True)
    long = V2.spain_fruit()
    W = D_wide = CD.wide(long)
    treatments = sorted(set(W.index.get_level_values("treatment")))
    raw = {t: covariates(t, 18.0) for t in treatments}
    m, s = standardiser(list(raw.values()))
    conds = {t: ((raw[t] - m) / s).astype(np.float32) for t in treatments}
    rng = np.random.default_rng(SEED)
    fold = np.empty(len(W), int)
    for t, idx in W.groupby(level="treatment").indices.items():
        fold[idx] = rng.permutation(len(idx)) % 5
    results = dict(cv={}, loto={}, wd_choice={})
    per_fruit = []
    for v in range(5):
        tr, te = W.iloc[fold != v], W.iloc[fold == v]
        # inner CV for weight decay (2 inner folds to keep cost down)
        inner = np.random.default_rng(SEED + v).permutation(len(tr)) % 2
        best = min((float(np.mean([mae(fit(conds, tr.iloc[inner != j], SPAIN_DAYS, wd, seed=v, steps=1500),
                                       conds, tr.iloc[inner == j], SPAIN_DAYS)[0] for j in (0, 1)])), wd)
                   for wd in (1e-4, 1e-3, 1e-2))
        wd = best[1]
        model = fit(conds, tr, SPAIN_DAYS, wd, seed=v)
        e, pf = mae(model, conds, te, SPAIN_DAYS)
        results["cv"][f"fold{v}"] = e
        results["wd_choice"][f"fold{v}"] = wd
        per_fruit += list(zip(te.index.get_level_values("fruit"), pf))
        torch.save(model.state_dict(), OUT / f"ude_fold{v}.pt")
        print("fold", v, "wd", wd, "MAE", round(e, 2), flush=True)
    results["cv_mean_per_fruit"] = float(np.mean([p for _, p in per_fruit]))
    pd.DataFrame(per_fruit, columns=["fruit", "mae"]).to_csv(OUT / "cv_per_fruit.csv", index=False)
    for t in treatments:
        tr, te = W[W.index.get_level_values("treatment") != t], W[W.index.get_level_values("treatment") == t]
        model = fit(conds, tr, SPAIN_DAYS, 1e-3, seed=7)
        results["loto"][t] = mae(model, conds, te, SPAIN_DAYS)[0]
        print("LOTO", t, round(results["loto"][t], 2), flush=True)
    # full fit -> symbolic law -> refit law in the same observation model (CV)
    full = fit(conds, W, SPAIN_DAYS, 1e-3, seed=11)
    torch.save(full.state_dict(), OUT / "ude_full.pt")
    with torch.no_grad():
        Fl, rl = [], []
        for t in treatments:
            Fl.append(library(raw[t])[0])
            rl.append(full.rate(torch.as_tensor(conds[t])).numpy())
    F, r = np.vstack(Fl), np.concatenate(rl)
    names = library(raw[treatments[0]])[1]
    law = {}
    for thr in (1e-3, 1e-2, 5e-2, 1e-1):
        terms, coef = stlsq(F, r, names, thr)
        fit_r2 = 1 - np.mean((F @ coef - r) ** 2) / np.var(r)
        law[str(thr)] = dict(terms=terms, r2_vs_ude_rate=float(fit_r2), n_terms=len(terms))
    results["symbolic"] = law
    # selection rule (fixed before scoring; deviation 1 clarifies 'threshold by inner CV'):
    # the sparsest law whose rate reproduces the full-data UDE rate with R^2 >= 0.95
    ok = [(v["n_terms"], float(k)) for k, v in law.items() if v["r2_vs_ude_rate"] >= 0.95 and v["n_terms"] > 0]
    if ok:
        thr = min(ok)[1]
        _, coef = stlsq(F, r, names, thr)
        keep = coef != 0
        lib_conds = {t: library(raw[t])[0][:, keep].astype(np.float32) for t in treatments}
        law_cv = []
        for v in range(5):
            tr, te = W.iloc[fold != v], W.iloc[fold == v]
            lm = fit_law(lib_conds, tr, SPAIN_DAYS, keep, seed=v)
            law_cv += mae(lm, lib_conds, te, SPAIN_DAYS)[1]
        results["symbolic_selected"] = dict(threshold=thr, terms=[n for n, k in zip(names, keep) if k],
                                            cv_mae=float(np.mean(law_cv)))
    else:
        results["symbolic_selected"] = "no law reached R^2 >= 0.95"
    # Chile (secondary, previously viewed): 12 C noBox covariates with the Spain standardiser
    chile = CD.wide(CD.chile())
    craw = {"noBox": covariates("noBox", 12.0)}
    cconds = {"noBox": ((craw["noBox"] - m) / s).astype(np.float32)}
    chile = chile[~np.isnan(chile.to_numpy(float)[:, 0])]
    results["chile_secondary"] = mae(full, cconds, chile, CHILE_DAYS)[0]
    (OUT / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
