"""POST-HOC (not preregistered), added 2 Dec 2026 after the referee review.

Study 1 picked its symbolic-law terms from a UDE fitted to all 300 fruit, then cross-validated only the
coefficients, so the law's 79.85 Hz CV MAE is not fully out-of-sample. Here the whole pipeline is nested:
for each outer fold, the UDE already trained on that fold's training fruit (results_study1/ude_fold{v}.pt)
supplies the rate, STLSQ + the same selection rule (sparsest law with R^2 >= 0.95 against that UDE's rate)
picks the terms, the law is refitted on the training fruit only and scored on the held-out fruit.
Also reports how stable the selected terms are across folds. Data, folds and seeds as in study1_ude.py.
python study1_nested_law.py -> results_study1/nested_law.json
"""
from __future__ import annotations

import json

import numpy as np
import torch

import study1_ude as S1


def main():
    long = S1.V2.spain_fruit()
    W = S1.CD.wide(long)
    treatments = sorted(set(W.index.get_level_values("treatment")))
    raw = {t: S1.covariates(t, 18.0) for t in treatments}
    m, s = S1.standardiser(list(raw.values()))
    conds = {t: ((raw[t] - m) / s).astype(np.float32) for t in treatments}
    rng = np.random.default_rng(S1.SEED)                       # identical fold construction to study1_ude.main
    fold = np.empty(len(W), int)
    for t, idx in W.groupby(level="treatment").indices.items():
        fold[idx] = rng.permutation(len(idx)) % 5
    names = S1.library(raw[treatments[0]])[1]
    per_fruit, folds = [], {}
    for v in range(5):
        tr, te = W.iloc[fold != v], W.iloc[fold == v]
        ude = S1.UDE(seed=v)
        ude.load_state_dict(torch.load(S1.OUT / f"ude_fold{v}.pt"))
        with torch.no_grad():
            F = np.vstack([S1.library(raw[t])[0] for t in treatments])
            r = np.concatenate([ude.rate(torch.as_tensor(conds[t])).numpy() for t in treatments])
        cands = []
        for thr in (1e-3, 1e-2, 5e-2, 1e-1):
            terms, coef = S1.stlsq(F, r, names, thr)
            r2 = 1 - np.mean((F @ coef - r) ** 2) / np.var(r)
            if r2 >= 0.95 and len(terms) > 0:
                cands.append((len(terms), thr, coef, r2))
        if not cands:
            folds[f"fold{v}"] = "no law reached R^2 >= 0.95"
            continue
        n, thr, coef, r2 = min(cands, key=lambda c: (c[0], c[1]))
        keep = coef != 0
        lib = {t: S1.library(raw[t])[0][:, keep].astype(np.float32) for t in treatments}
        lm = S1.fit_law(lib, tr, S1.SPAIN_DAYS, keep, seed=v)
        e, pf = S1.mae(lm, lib, te, S1.SPAIN_DAYS)
        per_fruit += pf
        folds[f"fold{v}"] = dict(threshold=thr, terms=[nm for nm, k in zip(names, keep) if k], r2_vs_fold_ude=float(r2),
                                 law_coefficients_raw=lm.c.detach().numpy().tolist(), cv_mae=e)
        print(v, folds[f"fold{v}"]["terms"], round(e, 2), flush=True)
    term_sets = [tuple(f["terms"]) for f in folds.values() if isinstance(f, dict)]
    res = dict(note="Post-hoc nested symbolic-law CV (terms chosen inside each outer fold). Not preregistered.",
               nested_cv_mae_per_fruit=float(np.mean(per_fruit)) if per_fruit else None,
               n_fruit_scored=len(per_fruit), folds=folds,
               term_frequency={nm: sum(nm in ts for ts in term_sets) for nm in names},
               identical_term_sets_across_folds=len(set(term_sets)) == 1,
               compare=dict(ude_cv=80.44993794759114, law_cv_terms_from_full_data=79.85056486341688,
                            v2_gp=78.8, v2_mechanism_rate_refit=93.9, v2_mechanism_published=105.6))
    (S1.OUT / "nested_law.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("nested_cv_mae_per_fruit", "term_frequency", "identical_term_sets_across_folds")}, indent=1))


if __name__ == "__main__":
    main()
