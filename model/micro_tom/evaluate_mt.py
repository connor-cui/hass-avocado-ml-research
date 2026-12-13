"""Micro-Tom development evaluation: leave-one-lab-out (protocol v1.0 sections 8-11; brief Phase 7).

AI-written (Claude), 2026-12-13. Pre-planned adaptation of model/ailsa_craig/evaluate_ac.py at tag
cultivar-pipeline-v1 (commit fa40099d0ece49e5e8bd9b3d7749b5559def5792, SHA-256
799bca4ea1afbf88d4a884077779bacb335e85095885be7f782f6141b99a7806). Copied logic, with these changes only:
  - data/series from model/micro_tom (loader guard), per-series log offset c_i, lab x basis scales, label weights;
  - cold start: f0 = expit(logit f*(T) + pooled gap), the pooled gap being the lab-weighted mean of the training
    gaps of the held-out series' start-stage group under the evaluate_ac.gap_groups rule (>= 3 training series
    from >= 2 labs, else all training series); gap floor 0.05 (cold_f0), lab scale 0 (protocol sections 8, 10);
  - warm start (k = 2): as evaluate_ac.mech_warm (f0 and lab scale refitted with their priors, f0 kept above f*);
  - comparator: SITAR-type curve (baseline_sitar_mt.fit_sitar, df 5) on the Arrhenius 25 C-equivalent axis; cold
    shift = lab-weighted mean conditional-mode shift of the same stage group, size 0; warm = shift and size fitted
    to the first 2 points with priors N(median, 5^2) and N(median, 1^2) around the training medians
    (evaluate_ac.templ_warm). Start agreement: >= 2 of 4 within 1e-4 of the best, else one 12-start rerun;
  - naive: flat forecast (shape score = SD of the centred observations);
  - shape score (protocol section 10) and the temperature grid for unstated temperatures (section 11.3);
  - the Ailsa Craig v2 / mixture / CRPS outputs are not copied (not in the Micro-Tom protocol's primary set);
    interval coverage and PIT are computed by model/micro_tom/diagnostics_mt.py from the saved fold fits.

Run: python -I model/micro_tom/evaluate_mt.py lolo --set primary --starts 100 --workers 2 --tag <tag>
Folds run one after another, each saving its own JSON (results/micro_tom_fit/lolo_<tag>_<fold>.json), so the run
can be split into ~1 h pieces (--folds P04,P05) and resumed.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
import json
import time
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit, logit
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402
from model.micro_tom import baseline_sitar_mt as BS  # noqa: E402
from model.micro_tom import capacity_mt as CAP  # noqa: E402

OUT = F.OUT
GRID = np.round(np.arange(19.0, 25.0 + 1e-9, 0.5), 2)
GRID_W = norm.pdf(GRID, 22.0, 1.5)
GRID_W = GRID_W / GRID_W.sum()
GRID_SENS = np.round(np.arange(18.0, 26.0 + 1e-9, 0.5), 2)
STAGES = ["MG", "IG", "BR"]
SITAR_SEED = 20261211


# ------------------------------------------------------------------------------------------- scores
def zc(y, c):
    return np.log(np.clip(y, 0, None) + c)


def shape(y, pred, c):
    z, zh = zc(y, c), zc(pred, c)
    return float(np.sqrt(np.mean(((z - z.mean()) - (zh - zh.mean())) ** 2)))


def abs_rmse(y, pred, c):
    return float(np.sqrt(np.mean((zc(y, c) - zc(pred, c)) ** 2)))


def naive_shape(y, c):
    z = zc(y, c)
    return float(np.sqrt(np.mean((z - z.mean()) ** 2)))


# ------------------------------------------------------------------------------------------- mechanistic
def fstar(shared, temp_c):
    if "cap" in shared:
        return CAP.logit_fstar(shared, temp_c)
    return F.Problem._logit_fstar(shared, temp_c)


def gap_of(shared, temp_c, f0):
    lfs = fstar(shared, temp_c)
    return float(logit(f0) - (lfs if lfs is not None else 0.0))


def stage_group(train, sid_stage):
    """evaluate_ac.gap_groups rule: the stage group if it has >= 3 training series from >= 2 labs, else all;
    lab-equal weights."""
    grp = [i for i, s in enumerate(train) if s["stage"] == sid_stage]
    if len(grp) < 3 or len({train[i]["lab"] for i in grp}) < 2:
        grp = list(range(len(train)))
        name = "all"
    else:
        name = sid_stage
    labs = [train[i]["lab"] for i in grp]
    w = np.array([1.0 / labs.count(lab) for lab in labs])
    return name, grp, w / w.sum()


def group_gap(train, gaps, grp, w, temp, v2=False, stat="wmean"):
    """Pooled cold-start gap. Primary: lab-weighted mean over the group ("median" = plain median as in the parent's
    cold forecast, "wmedian" = lab-weighted median; both are sensitivities only). V2 (protocol section 10): lab-weighted
    least-squares line of the gap on (storage temperature - 22 C) over the group, evaluated at temp; the slope is
    set to 0 when the group's temperatures do not vary."""
    g = np.array([gaps[i] for i in grp])
    if stat == "median":
        return float(np.median(g))
    if stat == "wmedian":
        return _wmedian(g, w)
    if not v2:
        return float(np.sum(w * g))
    x = np.array([train[i]["temp"] for i in grp]) - 22.0
    xm = float(np.sum(w * x))
    sxx = float(np.sum(w * (x - xm) ** 2))
    gm = float(np.sum(w * g))
    b = float(np.sum(w * (x - xm) * (g - gm)) / sxx) if sxx > 1e-9 else 0.0
    return gm + b * ((temp - 22.0) - xm)


def cold_f0(shared, temp_c, gap, floor=0.05):
    lfs = fstar(shared, temp_c)
    if lfs is None:
        return float(expit(gap))
    return float(expit(lfs + max(gap, floor)))


def ser_at(ser, temp, times=None):
    s = dict(ser)
    s["temp"] = float(temp)
    if times is not None:
        s["t"] = np.asarray(times, float)
    return s


def mech_cold(prob, shared, gap, ser, temp):
    s = ser_at(ser, temp)
    return prob.predict(shared, cold_f0(shared, temp, gap), 0.0, s)


def mech_warm(prob, shared, ser, temp, k_fit=2):
    """evaluate_ac.mech_warm with the per-series offset: f0 (kept above f*) and lab scale refitted to the first
    k_fit points with their priors; shared values fixed."""
    s = ser_at(ser, temp)
    t, y, c = s["t"], s["y"], s["c"]
    lfs = fstar(shared, temp)
    lb = (lfs + 0.02) if lfs is not None else -8.0

    def res(q):
        try:
            yh = prob.predict(shared, float(expit(q[0])), q[1], s, times=t[:k_fit])
        except (RuntimeError, ValueError):
            return np.full(k_fit + 2, 50.0)
        return np.r_[(zc(y[:k_fit], c) - zc(yh, c)) / prob.sigma,
                     (q[0] - F.F0_PRIOR_MU) / F.F0_PRIOR_SD, q[1] / prob.lab_sd]
    best = None
    for off in [0.05, 0.5, 1.5, 3.0]:
        r = least_squares(res, [min(lb + off, 5.9), 0.0], bounds=([lb, -3], [6, 3]))
        if best is None or r.cost < best.cost:
            best = r
    return prob.predict(shared, float(expit(best.x[0])), best.x[1], s)


def base_fold(opts, held):
    tag = opts.get("seed_from")
    if not tag:
        return None
    p = OUT / f"lolo_{tag}_{held}.json"
    return json.loads(p.read_text()) if p.exists() else None


def base_start(prob, base):
    """The base fold optimum mapped into this problem's parameter vector (nested parameters at their base values);
    used as one extra, non-random start, so the variant cannot miss the base optimum (acceptance counts random
    starts only)."""
    xb = np.asarray(base["fit"]["x"], float)
    if base["train"] != [s["id"] for s in prob.series]:
        return None
    ns = len(prob.series)
    nl_base = len(base["fit"]["lab_scale"])
    kb = len(xb) - ns - nl_base
    head = [np.log(base["fit"]["shared"].get(name, CAP.CAP_NESTED if name == "cap" else np.nan))
            for name in prob.free_shared]
    f0 = xb[kb:kb + ns]
    if nl_base == len(prob.labs):
        scales = xb[kb + ns:]
    else:   # E3: every series starts at its base lab scale
        ls = {k: np.log(v) for k, v in base["fit"]["lab_scale"].items()}
        orig = {s["lab_basis"]: s.get("lab_basis_orig", s["lab_basis"]) for s in prob.series}
        scales = np.array([ls[orig[lab]] for lab in prob.labs])
    return np.r_[head, f0, scales]


# Exploratory E3 (never the verdict): one scale factor per series instead of per lab x basis, prior SD 1.0 (the SD
# that the SITAR comparator's warm task puts on its per-series log size). The model's peak height is otherwise
# shared by all series of a lab, while SITAR has a per-series size; the Phase 7 fit figure shows peak heights that
# differ ~10-fold within lab P04, which the fit absorbs by distorting f0 and so the curve's shape.
E3_SCALE_SD = 1.0


def series_scaled(train):
    return [dict(s, lab_basis=s["id"], lab_basis_orig=s["lab_basis"]) for s in train]


def fit_problem(train, starts, workers, seed, opts, held=None):
    """Full fit with the section 8 rules (sigma iteration, final multistart, 300-start rerun if < 5 within 0.1)."""
    fixed = {}
    if not opts.get("free_kdiff"):
        fixed["kdiff_ref"] = float(F.kdiff_ref_from_25c(opts.get("kdiff25", F.KDIFF25)))
    if opts.get("fixed_parent"):
        ps = F.parent_shared("ailsa_craig")
        fixed.update({k: ps[k] for k in ["Vmax", "kclim_ref", "Km_clim"]})
    parent = opts.get("parent", "ailsa_craig")
    cls = CAP.ProblemCap if opts.get("e1_cap") else F.Problem
    lab_sd = opts.get("lab_sd")
    if opts.get("e3_series_scale"):
        train = series_scaled(train)
        lab_sd = lab_sd or E3_SCALE_SD
    prob = cls(train, sigma=0.3, fixed=fixed, c0_mode="qss", weighting="lab",
                     parent=None if (parent == "none" or opts.get("fixed_parent")) else parent,
                     lab_sd=lab_sd, likelihood=opts.get("likelihood", "gauss"),
                     free_kdiff=opts.get("free_kdiff", False))
    base = base_fold(opts, held)
    if base is not None and opts.get("reuse_fit"):
        # same fit as the base package (variants that change only the cold-start rule, e.g. V2)
        prob.sigma = float(base["fit"]["sigma"])
        summ = dict(base["fit"])
        summ["reused_from"] = opts["seed_from"]
        return prob, {"x": base["fit"]["x"], "cost": base["fit"]["cost"]}, summ
    x_base = base_start(prob, base) if base is not None else None
    extra0 = [x_base] if x_base is not None else None
    res, hist = F.fit_until_sigma_converges(prob, max(10, starts // 3), workers, seed=seed, extra=extra0)
    final = F.multistart(prob, starts, workers, seed=seed + 7000,
                         extra=[res[0]["x"]] + ([x_base] if x_base is not None else []))
    final = [r for r in final if r.get("ok") or np.isfinite(r["cost"])]
    n_rand, n_hit = F.acceptance_count(final)
    rerun = False
    if n_hit < 5 and prob.free_shared and not opts.get("no_rerun"):
        more = F.multistart(prob, 300, workers, seed=seed + 9000, extra=[final[0]["x"]])
        final = sorted(final + [r for r in more if r.get("ok") or np.isfinite(r["cost"])], key=lambda r: r["cost"])
        n_rand, n_hit = F.acceptance_count(final)
        rerun = True
    best = final[0]
    summ = F.summarise(prob, best)
    summ.update({"random_starts_final": n_rand, "random_starts_within_0p1_nll": n_hit, "rerun_300": rerun,
                 "convergence_pass": bool(n_hit >= 5 or not prob.free_shared), "sigma_history": hist,
                 "options": prob.options(), "x": list(map(float, best["x"]))})
    summ["bounds_pass"] = not any(summ["shared_at_bound"].values())
    summ["threshold_pass"] = all(v["above"] for v in summ["threshold"].values())
    return prob, best, summ


# ------------------------------------------------------------------------------------------- SITAR comparator
def with_axis(series, q10=None):
    out = []
    for s in series:
        s2 = dict(s)
        s2["t25"] = BS.t25_q10(s["t"], s["temp"]) if q10 else BS.t25_arrhenius(s["t"], s["temp"])
        s2["z"] = zc(s["y"], s["c"])
        out.append(s2)
    return out


def fit_sitar_rule(train, df=5):
    fit = BS.fit_sitar(train, df, n_starts=4, seed=SITAR_SEED)
    agree, rerun = fit["starts_agree"], False
    if agree < 2:
        fit2 = BS.fit_sitar(train, df, n_starts=12, seed=SITAR_SEED + 1)
        rerun = True
        if fit2["nll"] < fit["nll"]:
            fit = fit2
        agree = fit["starts_agree"]
    fit["rerun_12"] = rerun
    return fit


def sitar_cold(fit, train, ser, temp, q10=None, stat="wmean"):
    _, grp, w = stage_group(train, ser["stage"])
    b = np.array([fit["b"][train[i]["id"]] for i in grp])
    # stat matches --gap-stat, so a pooling sensitivity changes the model's and SITAR's cold rules alike
    bbar = float(np.median(b)) if stat == "median" else _wmedian(b, w) if stat == "wmedian" else float(np.sum(w * b))
    t25 = BS.t25_q10(ser["t"], temp) if q10 else BS.t25_arrhenius(ser["t"], temp)
    return np.exp(fit["h"](t25 - bbar)) - ser["c"], bbar


def sitar_warm(fit, ser, temp, k_fit=2, q10=None):
    t25 = BS.t25_q10(ser["t"], temp) if q10 else BS.t25_arrhenius(ser["t"], temp)
    z = zc(ser["y"], ser["c"])
    b0 = float(np.median(list(fit["b"].values())))
    a0 = float(np.median(list(fit["a"].values())))
    s = max(float(fit["s"]), 0.05)

    def res(q):
        return np.r_[(z[:k_fit] - (q[1] + fit["h"](t25[:k_fit] - q[0]))) / s, (q[0] - b0) / 5.0, (q[1] - a0) / 1.0]
    r = least_squares(res, [b0, a0])
    return np.exp(r.x[1] + fit["h"](t25 - r.x[0])) - ser["c"]


# ------------------------------------------------------------------------------------------- aligned mean curve
# Copied logic of model/ailsa_craig/baseline_aligned.py + baseline_meancurve.build_curve at the tag (SHA-256 of
# baseline_aligned.py 3ac0ccade99615dabbe02fd0b9fbf127f4acd0132ac1c819f493023d912f47a6): peak-aligned, lab-weighted
# Nadaraya-Watson mean of z on tau = t25 - tp (bandwidth 2 d); cold forecast m(t25 - tp_hat), tp_hat = lab-weighted
# median peak day of the stage group (gap_groups rule). Changes: Arrhenius axis and per-series z (as SITAR).
# Reported in every fold; it is the named fallback comparator if SITAR cannot be fitted (protocol section 9).
def _wmedian(v, w):
    o = np.argsort(v)
    v, w = np.asarray(v, float)[o], np.asarray(w, float)[o]
    cw = np.cumsum(w) / w.sum()
    i = int(np.searchsorted(cw, 0.5))
    return float(v[i]) if not np.isclose(cw[i], 0.5) else float((v[i] + v[i + 1]) / 2)


def aligned_fit(trax, h=2.0):
    labs = {}
    for s in trax:
        labs.setdefault(s["lab"], []).append(s)
    tt, zz, ww, tp = [], [], [], {}
    for lab, sers in labs.items():
        for s in sers:
            n = len(s["y"])
            tp[s["id"]] = float(s["t25"][int(np.argmax(s["y"]))])
            tt.append(s["t25"] - tp[s["id"]]); zz.append(s["z"])
            ww.append(np.full(n, 1.0 / (len(labs) * len(sers) * n)))
    tt, zz, ww = map(np.concatenate, (tt, zz, ww))

    def m(t):
        t = np.atleast_1d(np.asarray(t, float))
        k = ww[None, :] * np.exp(-0.5 * ((t[:, None] - tt[None, :]) / h) ** 2)
        den = k.sum(1)
        out = (k * zz[None, :]).sum(1) / np.where(den > 1e-300, den, 1.0)
        near = zz[np.argmin(np.abs(t[:, None] - tt[None, :]), axis=1)]
        return np.where(den > 1e-300, out, near)
    return {"m": m, "tp": tp}


def aligned_cold(al, trax, ser, temp, q10=None):
    _, grp, w = stage_group(trax, ser["stage"])
    tph = _wmedian([al["tp"][trax[i]["id"]] for i in grp], w)
    t25 = BS.t25_q10(ser["t"], temp) if q10 else BS.t25_arrhenius(ser["t"], temp)
    return np.exp(al["m"](t25 - tph)) - ser["c"]


# ------------------------------------------------------------------------------------------- one fold
def temps_for(ser, grid):
    return list(grid) if not ser["temp_stated"] else [ser["temp"]] * len(grid)


def run_fold(held, series, opts, starts, workers, series_test=None):
    train = [s for s in series if s["lab"] != held]
    test = [s for s in (series_test or series) if s["lab"] == held and s["role"] == "scored" and len(s["t"]) >= 4]
    seed = sum(map(ord, held)) * 7 + 11
    t0 = time.time()
    prob, best, fitsum = fit_problem(train, starts, workers, seed, opts, held=held)
    shared, f0, _ = prob.unpack(np.asarray(best["x"]))
    gaps = [gap_of(shared, s["temp"], f0[i]) for i, s in enumerate(train)]
    trax = with_axis(train, opts.get("q10"))
    al = aligned_fit(trax)
    try:
        sit = fit_sitar_rule(trax, opts.get("sitar_df", 5))
        sitar_failed = None
    except Exception as e:      # comparator failure -> named fallback (protocol sections 9 and 11.5)
        sit, sitar_failed = None, str(e)
    rows = []
    grid = GRID_SENS if opts.get("grid") == "sens" else GRID
    for ser in test:
        gname, grp, w = stage_group(train, ser["stage"])
        for T in temps_for(ser, grid):
            gap = group_gap(train, gaps, grp, w, T, v2=opts.get("v2", False), stat=opts.get("gap_stat", "wmean"))
            r = {"held": held, "series": ser["id"], "T": float(T), "temp_stated": ser["temp_stated"],
                 "weight": ser["weight"], "labels": ser["labels"], "n": len(ser["t"]), "stage_group": gname,
                 "pooled_gap": gap}
            try:
                mc = mech_cold(prob, shared, gap, ser, T)
                ok = bool(np.all(np.isfinite(mc)))
            except Exception:
                mc, ok = np.full(len(ser["t"]), np.nan), False
            ac = aligned_cold(al, trax, ser, T, opts.get("q10"))
            if sit is not None:
                sc, bbar = sitar_cold(sit, trax, ser, T, opts.get("q10"), opts.get("sitar_gap_stat", "wmean"))
            else:
                sc, bbar = ac, np.nan
            r.update({"mech_ok": ok, "mech_cold_shape": shape(ser["y"], mc, ser["c"]) if ok else np.nan,
                      "mech_cold_abs": abs_rmse(ser["y"], mc, ser["c"]) if ok else np.nan,
                      "sitar_cold_shape": shape(ser["y"], sc, ser["c"]),
                      "sitar_cold_abs": abs_rmse(ser["y"], sc, ser["c"]),
                      "naive_shape": naive_shape(ser["y"], ser["c"]), "sitar_bbar": bbar,
                      "aligned_cold_shape": shape(ser["y"], ac, ser["c"]), "comparator_is_fallback": sit is None,
                      "aligned_cold_pred": [float(v) for v in ac],
                      "mech_cold_pred": [float(v) for v in mc], "sitar_cold_pred": [float(v) for v in sc]})
            try:
                mw = mech_warm(prob, shared, ser, T)
                if sit is None:
                    raise RuntimeError("SITAR failed; no warm comparator")
                sw = sitar_warm(sit, ser, T, q10=opts.get("q10"))
                yk, ck = ser["y"][2:], ser["c"]
                r.update({"mech_warm_shape": shape(yk, mw[2:], ck), "sitar_warm_shape": shape(yk, sw[2:], ck),
                          "mech_warm_pred": [float(v) for v in mw], "sitar_warm_pred": [float(v) for v in sw]})
            except Exception as e:   # recorded, never hidden
                r.update({"warm_error": str(e)})
            rows.append(r)
    return {"held": held, "train": [s["id"] for s in train], "test": [s["id"] for s in test],
            "fit": fitsum, "sigma": prob.sigma, "gaps": dict(zip([s["id"] for s in train], gaps)),
            "sitar": ({"s": float(sit["s"]), "s_a": float(sit["s_a"]), "s_b": float(sit["s_b"]),
                       "nll": float(sit["nll"]), "starts_agree": int(sit["starts_agree"]),
                       "rerun_12": sit["rerun_12"], "converged": bool(sit["success"]),
                       "b": {k: float(v) for k, v in sit["b"].items()},
                       "a": {k: float(v) for k, v in sit["a"].items()}} if sit is not None
                      else {"failed": sitar_failed}),
            "rows": rows, "minutes": round((time.time() - t0) / 60, 1),
            "series_data": {s["id"]: {"t": s["t"].tolist(), "y": s["y"].tolist(), "c": s["c"], "temp": s["temp"]}
                            for s in test}}


# ------------------------------------------------------------------------------------------- lab scores
def lab_scores(fold, key_m="mech_cold_shape", key_c="sitar_cold_shape", grid_w=GRID_W):
    """Per-T lab scores (label-weighted mean over scored series) and the grid-weighted d (section 11.3)."""
    rows = fold["rows"]
    if not rows:
        return None
    sids = sorted({r["series"] for r in rows})
    nT = len(grid_w)
    Sm, Sc = np.zeros(nT), np.zeros(nT)
    wsum = 0.0
    for sid in sids:
        rr = [r for r in rows if r["series"] == sid]
        w = rr[0]["weight"]
        m = np.array([r.get(key_m, np.nan) for r in rr], float)
        c = np.array([r.get(key_c, np.nan) for r in rr], float)
        Sm += w * m
        Sc += w * c
        wsum += w
    Sm, Sc = Sm / wsum, Sc / wsum
    d = Sm - Sc
    return {"S_model_T": Sm.tolist(), "S_comp_T": Sc.tolist(), "d_T": d.tolist(),
            "S_model": float(grid_w @ Sm), "S_comp": float(grid_w @ Sc), "d": float(grid_w @ d)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["lolo"])
    ap.add_argument("--set", default="primary")
    ap.add_argument("--folds", default=None, help="comma list of clusters (default: all scoring folds)")
    ap.add_argument("--starts", type=int, default=100)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--kdiff25", type=float, default=F.KDIFF25)
    ap.add_argument("--free-kdiff", action="store_true")
    ap.add_argument("--parent", default="ailsa_craig")
    ap.add_argument("--lab-sd", type=float, default=None)
    ap.add_argument("--likelihood", default="gauss")
    ap.add_argument("--sd-mult", type=float, default=1.0)
    ap.add_argument("--offset-rule", default="primary")
    ap.add_argument("--fixed-parent", action="store_true")
    ap.add_argument("--q10", action="store_true", help="comparator axis Q10 = 2 (sensitivity)")
    ap.add_argument("--sitar-df", type=int, default=5)
    ap.add_argument("--grid", default="primary", choices=["primary", "sens"])
    ap.add_argument("--no-rerun", action="store_true")
    ap.add_argument("--v2", action="store_true", help="variant V2: stage-group gap + linear temperature covariate")
    ap.add_argument("--seed-from", default=None, help="base LOLO tag: add its fold optimum as one extra start")
    ap.add_argument("--reuse-fit", action="store_true", help="reuse the --seed-from fold fits unchanged")
    ap.add_argument("--gap-stat", default="wmean", choices=["wmean", "median", "wmedian"],
                    help="cold-start gap pooling (wmean = primary; others are sensitivities)")
    ap.add_argument("--unres-scale", type=float, default=1.0, help="scale on units-unresolved series (sensitivity)")
    ap.add_argument("--scale-test-only", action="store_true",
                    help="with --unres-scale: rescale only the held-out scored series; both forecasts train on the "
                         "primary values")
    ap.add_argument("--match-sitar-gap", action="store_true",
                    help="with --gap-stat: apply the same pooling statistic to SITAR's cold-start shift")
    ap.add_argument("--e3-series-scale", action="store_true", help="exploratory E3: one scale per series")
    ap.add_argument("--e1-cap", action="store_true", help="exploratory E1: production capacity (1 - f)^cap")
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    opts = {"kdiff25": a.kdiff25, "free_kdiff": a.free_kdiff, "parent": a.parent, "lab_sd": a.lab_sd,
            "likelihood": a.likelihood, "fixed_parent": a.fixed_parent, "q10": a.q10, "sitar_df": a.sitar_df,
            "grid": a.grid, "no_rerun": a.no_rerun, "set": a.set, "sd_mult": a.sd_mult,
            "offset_rule": a.offset_rule, "v2": a.v2, "seed_from": a.seed_from, "reuse_fit": a.reuse_fit,
            "gap_stat": a.gap_stat, "unres_scale": a.unres_scale, "e1_cap": a.e1_cap, "e3_series_scale": a.e3_series_scale,
            "sitar_gap_stat": a.gap_stat if a.match_sitar_gap else "wmean", "scale_test_only": a.scale_test_only}
    if a.v2 and a.gap_stat != "wmean":
        raise SystemExit("--v2 and --gap-stat cannot be combined")
    series = F.load_series(sets_mt.SETS[a.set], sd_dig_mult=a.sd_mult, offset_rule=a.offset_rule,
                           unres_scale=1.0 if a.scale_test_only else a.unres_scale)
    series_test = (F.load_series(sets_mt.SETS[a.set], sd_dig_mult=a.sd_mult, offset_rule=a.offset_rule,
                                 unres_scale=a.unres_scale) if a.scale_test_only else None)
    folds = a.folds.split(",") if a.folds else sets_mt.folds()
    OUT.mkdir(parents=True, exist_ok=True)
    for held in folds:
        p = OUT / f"lolo_{a.tag}_{held}.json"
        if p.exists():
            print(f"{held}: exists, skipped")
            continue
        res = run_fold(held, series, opts, a.starts, a.workers, series_test=series_test)
        res["options"] = opts
        gw = GRID_W if a.grid == "primary" else np.full(len(GRID_SENS), 1.0 / len(GRID_SENS))
        res["lab_cold"] = lab_scores(res, grid_w=gw)
        res["lab_warm"] = lab_scores(res, "mech_warm_shape", "sitar_warm_shape", grid_w=gw)
        res["lab_naive_vs_comp"] = lab_scores(res, "naive_shape", "sitar_cold_shape", grid_w=gw)
        p.write_text(json.dumps(res, indent=1, default=float))
        lc = res["lab_cold"]
        print(f"{held}: {res['minutes']} min; fit conv {res['fit']['convergence_pass']} bounds "
              f"{res['fit']['bounds_pass']} thr {res['fit']['threshold_pass']}; "
              + (f"S_model {lc['S_model']:.3f} S_comp {lc['S_comp']:.3f} d {lc['d']:+.3f}" if lc else "no scored"))


if __name__ == "__main__":
    main()
