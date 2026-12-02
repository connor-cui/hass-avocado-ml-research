"""Preregistered thermal-time study (protocol.json). python run.py  ->  results/"""
from __future__ import annotations

import json
import math
import sys

import numpy as np
import pandas as pd

import data as D

def _load_cranfield_ml():
    """Import the Cranfield study's ml.py (Ridge, GP, MLPEnsemble; numpy only) without clashing with this
    study's own `data` module: the Cranfield ml.py imports a module named `data` too."""
    import importlib.util
    cdir = D.ROOT / "model" / "hass_cranfield_firmness"
    own = sys.modules.pop("data")
    try:
        sys.path.insert(0, str(cdir))
        spec = importlib.util.spec_from_file_location("cranfield_ml", cdir / "ml.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(cdir))
        sys.modules["cranfield_data"] = sys.modules.pop("data", None)
        sys.modules["data"] = own
    return mod


CML = _load_cranfield_ml()

OUT = D.HERE / "results"
SEED = 20261202
R_GAS, TREF = 8.314, 293.15
FROZEN = json.loads((D.ROOT / "model/hass_independent_harvest/frozen_predictions.json").read_text())
MC = FROZEN["monte_carlo"]["chamber_0.0_uL_L"]
RATIO_10_20 = FROZEN["central"]["chamber_0.0_uL_L"]["ratio_T10_over_T20"]["firmness_below_15N_day"]
RATIO_AMB_20 = FROZEN["central"]["chamber_0.0_uL_L"]["ratio_Tamb_over_T20"]["firmness_below_15N_day"]
EA_PUBLISHED = {"firmness": R_GAS * math.log(2.63) / (1 / 283.15 - 1 / 293.15),
                "hue": R_GAS * math.log(3.35) / (1 / 283.15 - 1 / 293.15)}
EA_GRID = np.arange(0.0, 150001.0, 5000.0)
EARLY = 4          # first four photo days (t = 0..3)


def w(T_C, Ea):
    return np.exp(-(Ea / R_GAS) * (1.0 / (np.asarray(T_C) + 273.15) - 1.0 / TREF))


# ----------------------------------------------------------------------------- fruit table
def fruit_table() -> pd.DataFrame:
    ph = D.photos()
    fd = D.fruit_days(ph)
    fd["t"] = fd.day - fd.day.groupby(fd.fruit).transform("min")
    rows = []
    side3 = ph.assign(t=ph.day - ph.groupby("fruit").day.transform("min"))
    side3 = side3[side3.t == EARLY - 1].pivot_table(index="fruit", columns="side", values="stage")
    for f, g in fd.groupby("fruit"):
        g = g.sort_values("t")
        early = g[g.t < EARLY].set_index("t").score.reindex(range(EARLY))
        rec = dict(fruit=f, group=g.group.iloc[0], T_C=D.TEMP_C[g.group.iloc[0]], last_t=int(g.t.max()))
        for j in range(EARLY):
            rec[f"s{j}"] = early.iloc[j]
        rec["slope"] = float(np.polyfit(np.arange(EARLY), early.ffill().bfill().to_numpy(), 1)[0])
        rec["side_diff3"] = float(abs(side3.loc[f].get("a", np.nan) - side3.loc[f].get("b", np.nan))) if f in side3.index else np.nan
        for ev, thr in (("T3", 3.0), ("T5", 5.0)):
            hit = g[g.score >= thr]
            rec[ev] = float(hit.t.min()) if len(hit) else np.nan
            rec[f"{ev}_censored"] = not len(hit)
        rows.append(rec)
    return pd.DataFrame(rows)


FEATURES = [f"s{j}" for j in range(EARLY)] + ["slope", "side_diff3"]


def eligible(df, ev):
    """Fruit that have not reached the event within the early window (they are the forecasting targets)."""
    return df[(df[ev].isna()) | (df[ev] >= EARLY)]


# ----------------------------------------------------------------------------- learners
class GPnc(CML.GP):
    """GP with constant columns dropped (fix found in the Cranfield review)."""
    def fit(self, X, y, groups=None, seed=0, **kw):
        self.keep = X.std(0) > 0
        return super().fit(X[:, self.keep], y, groups, seed=seed, **kw)

    def predict(self, X):
        return super().predict(X[:, self.keep])


class _ConstantGuard:
    """If no input varies in the training rows (e.g. every fruit still at stage 1 for days 0-3 at 10 C),
    the learner falls back to the training mean with the training SD as its uncertainty."""

    def __init__(self, base):
        self.base = base

    def fit(self, X, y, groups=None, seed=0):
        self.const = not (X.std(0) > 0).any()
        if self.const:
            self.mu, self.sd = float(np.mean(y)), float(np.std(y))
            return self
        self.m = self.base().fit(X, y, groups, seed=seed)
        return self

    def predict(self, X):
        if self.const:
            return np.full(len(X), self.mu), np.full(len(X), self.sd)
        return self.m.predict(X)


LEARNERS = {"ridge": lambda: _ConstantGuard(CML.Ridge), "gp": lambda: _ConstantGuard(GPnc),
            "mlp": lambda: _ConstantGuard(CML.MLPEnsemble)}


def design(df, with_temp=False):
    X = df[FEATURES].fillna(df[FEATURES].median()).to_numpy(float)
    if with_temp:
        X = np.hstack([X, df[["T_C"]].to_numpy(float)])
    return X


def fit_predict(name, tr, te, target_tr, with_temp=False, seed=SEED):
    X, Xt = design(tr, with_temp), design(te, with_temp)
    m = LEARNERS[name]().fit(X, target_tr, np.arange(len(tr)), seed=seed)
    return m.predict(Xt)[0]


def log_target(df, ev, Ea):
    return np.log(df[ev].to_numpy(float) * w(df.T_C.to_numpy(float), Ea))


def back(pred_log, T_C, Ea):
    return np.exp(pred_log) / w(T_C, Ea)


def cv_mae(tr, ev, Ea, name, with_temp=False, folds=5):
    """Within-training fruit-grouped CV error (days) for learner/warp selection."""
    d = tr.dropna(subset=[ev]).reset_index(drop=True)
    f = np.random.default_rng(SEED).permutation(len(d)) % folds
    errs = []
    for v in range(folds):
        a, b = d[f != v], d[f == v]
        p = back(fit_predict(name, a, b, log_target(a, ev, Ea), with_temp), b.T_C.to_numpy(float), Ea)
        errs.append(np.abs(p - b[ev].to_numpy(float)))
    return float(np.mean(np.concatenate(errs)))


def km_median(t, censored):
    """Kaplan-Meier median of event times with right censoring."""
    order = np.argsort(t)
    t, c = np.asarray(t, float)[order], np.asarray(censored, bool)[order]
    s, n = 1.0, len(t)
    for i, (ti, ci) in enumerate(zip(t, c)):
        if not ci:
            s *= 1 - 1 / (n - i)
            if s <= 0.5:
                return float(ti)
    return float("nan")


def c_index(pred, t, observed):
    num = den = 0.0
    for i in range(len(t)):
        if not observed[i]:
            continue
        later = t > t[i]
        den += later.sum()
        num += (pred[later] > pred[i]).sum() + 0.5 * (pred[later] == pred[i]).sum()
    return float(num / den) if den else float("nan")


# ----------------------------------------------------------------------------- one split
def run_split(df, name, train_groups, test_group):
    tr_all, te_all = df[df.group.isin(train_groups)], df[df.group == test_group]
    out, sel = [], {}
    for ev in ("T3", "T5"):
        tr = eligible(tr_all, ev).dropna(subset=[ev])
        te_el = eligible(te_all, ev)
        te = te_el.dropna(subset=[ev])
        Tt = te.T_C.to_numpy(float)
        preds = {}
        # naive population transfer and the frozen mechanism (scale-only)
        med = float(np.median(tr[ev]))
        preds["population"] = np.full(len(te), med)
        if train_groups == ["T20"]:
            ratio = RATIO_10_20 if test_group == "T10" else None
        elif train_groups == ["T10"]:
            ratio = 1 / RATIO_10_20
        else:
            ratio = None
        if ratio is not None:
            preds["mechanism_frozen"] = np.full(len(te), med * ratio)
        else:   # S3: scale the T20 training median by the frozen Tamb/T20 ratio
            preds["mechanism_frozen"] = np.full(len(te), float(np.median(tr[tr.group == "T20"][ev])) * RATIO_AMB_20)
        # learners, selected inside the training data only
        variants = {"ml_blind": (0.0, False), "ml_thermal_published_firmness": (EA_PUBLISHED["firmness"], False),
                    "ml_thermal_published_hue": (EA_PUBLISHED["hue"], False)}
        if len(train_groups) > 1:
            variants["ml_temperature_covariate"] = (0.0, True)
        for vname, (Ea, wt) in variants.items():
            scores = {ln: cv_mae(tr, ev, Ea, ln, wt) for ln in LEARNERS}
            best = min(scores, key=scores.get)
            sel[f"{ev}/{vname}"] = dict(learner=best, cv_mae=scores)
            preds[vname] = back(fit_predict(best, tr, te, log_target(tr, ev, Ea), wt), Tt, Ea)
        if len(train_groups) > 1:
            grid = {}
            for Ea in EA_GRID:
                grid[float(Ea)] = {ln: cv_mae(tr, ev, Ea, ln) for ln in LEARNERS}
            Ea_best, ln_best = min(((Ea, ln) for Ea in grid for ln in grid[Ea]), key=lambda p: grid[p[0]][p[1]])
            sel[f"{ev}/ml_thermal_learned"] = dict(learner=ln_best, Ea=Ea_best, cv_mae=grid[Ea_best][ln_best])
            preds["ml_thermal_learned"] = back(fit_predict(ln_best, tr, te, log_target(tr, ev, Ea_best)), Tt, Ea_best)
        obs = te[ev].to_numpy(float)
        for model, p in preds.items():
            for fr, pi, oi in zip(te.fruit, p, obs):
                out.append(dict(split=name, event=ev, model=model, fruit=fr, pred=float(pi), obs=float(oi),
                                abs_err=float(abs(pi - oi)), err=float(pi - oi)))
        sel[f"{ev}/test_counts"] = dict(eligible=int(len(te_el)), scored=int(len(te)),
                                        censored=int(te_el[ev].isna().sum()))
    return out, sel


def conformal_T5(df, name, train_groups, test_group, variants):
    """80% split-conformal on log time: calibrate on a fruit-grouped 20% hold-out of training."""
    rows = []
    tr_all, te_all = df[df.group.isin(train_groups)], df[df.group == test_group]
    tr = eligible(tr_all, "T5").dropna(subset=["T5"]).reset_index(drop=True)
    te = eligible(te_all, "T5").dropna(subset=["T5"])
    cal = np.random.default_rng(SEED + 1).permutation(len(tr)) % 5 == 0
    for vname, (Ea, wt, ln) in variants.items():
        a, c = tr[~cal], tr[cal]
        pc = fit_predict(ln, a, c, log_target(a, "T5", Ea), wt)
        q = np.quantile(np.abs(log_target(c, "T5", Ea) - pc), 0.8 * (1 + 1 / len(c)))
        pt = fit_predict(ln, a, te, log_target(a, "T5", Ea), wt)
        lo, hi = back(pt - q, te.T_C.to_numpy(float), Ea), back(pt + q, te.T_C.to_numpy(float), Ea)
        o = te.T5.to_numpy(float)
        rows.append(dict(split=name, model=vname, coverage80=float(np.mean((lo <= o) & (o <= hi))),
                         mean_width_days=float(np.mean(hi - lo))))
    return rows


def paired(scores, split, ev, a, b, rng):
    x = scores[(scores.split == split) & (scores.event == ev)].pivot_table(index="fruit", columns="model", values="abs_err")
    d = (x[a] - x[b]).dropna().to_numpy()
    bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
    return dict(split=split, event=ev, comparison=f"{a} - {b}", n=int(len(d)), mean=float(d.mean()),
                ci95=[float(np.quantile(bs, .025)), float(np.quantile(bs, .975))],
                a_better=int((d < 0).sum()), b_better=int((d > 0).sum()))


def main():
    OUT.mkdir(exist_ok=True)
    df = fruit_table()
    df.to_csv(OUT / "fruit_events.csv", index=False)
    splits = {"S1": (["T20"], "T10"), "S2": (["T10"], "T20"), "S3": (["T10", "T20"], "Tamb")}
    rows, sels = [], {}
    for name, (trg, teg) in splits.items():
        r, s = run_split(df, name, trg, teg)
        rows += r
        sels[name] = s
        print(name, "done", flush=True)
    sc = pd.DataFrame(rows)
    sc.to_csv(OUT / "scores.csv", index=False)
    (OUT / "selection.json").write_text(json.dumps(sels, indent=2, default=float), encoding="utf-8")
    summary = sc.groupby(["split", "event", "model"]).agg(mae=("abs_err", "mean"), bias=("err", "mean"),
                                                         n=("fruit", "size")).reset_index()
    summary.to_csv(OUT / "summary.csv", index=False)
    rng = np.random.default_rng(SEED)
    conf = []
    for s in ("S1", "S2"):
        for ev in ("T3", "T5"):
            conf.append(paired(sc, s, ev, "ml_thermal_published_firmness", "ml_blind", rng))
    for b in ("ml_temperature_covariate", "ml_blind"):
        conf.append(paired(sc, "S3", "T5", "ml_thermal_learned", b, rng))
    # C3: frozen Gwanpua hypotheses H2 and H3 on median T3 (Kaplan-Meier, all fruit)
    med = {g: km_median(df[df.group == g].T3.fillna(df[df.group == g].last_t), df[df.group == g].T3_censored)
           for g in ("T10", "T20", "Tamb")}
    lo, hi = MC["ratio_T10_over_T20"]["firmness_below_15N_day"]["q05"], MC["ratio_T10_over_T20"]["firmness_below_15N_day"]["q95"]
    c3 = dict(km_median_T3=med, ratio_T10_T20=med["T10"] / med["T20"], frozen_interval=[lo, hi],
              H2_inside=bool(lo <= med["T10"] / med["T20"] <= hi),
              ratio_Tamb_T20=med["Tamb"] / med["T20"], H3_Tamb_slower=bool(med["Tamb"] > med["T20"]))
    # secondary: conformal coverage and C-index for T5
    cover = []
    for name, (trg, teg) in splits.items():
        v = {"ml_blind": (0.0, False, sels[name]["T5/ml_blind"]["learner"]),
             "ml_thermal_published_firmness": (EA_PUBLISHED["firmness"], False,
                                               sels[name]["T5/ml_thermal_published_firmness"]["learner"])}
        if name == "S3":
            v["ml_thermal_learned"] = (sels[name]["T5/ml_thermal_learned"]["Ea"], False, sels[name]["T5/ml_thermal_learned"]["learner"])
            v["ml_temperature_covariate"] = (0.0, True, sels[name]["T5/ml_temperature_covariate"]["learner"])
        cover += conformal_T5(df, name, trg, teg, v)
    res = dict(confirmatory_C1_C2=conf, C3=c3, conformal_T5=cover,
               Ea_published_J_mol=EA_PUBLISHED, frozen_ratios_used=dict(T10_T20=RATIO_10_20, Tamb_T20=RATIO_AMB_20))
    (OUT / "results.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    print(summary.round(2).to_string())
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
