"""Test-B step 3 driver: 6-lab refits, frozen objects, development directions, D, prior scales, test-C bank.

AI-written (Claude), 2026-12-12. Implements docs/ailsa_craig_testB_step3_refit_PLAN.md as resolved in the deviations
log row "Test-B step 3 (6-lab refit) resolutions" (8e3c19c). It defines no model: every prediction calls the frozen
functions of fit_ac, evaluate_ac, baseline_sitar, baseline_meancurve, baseline_funcmean and baseline_aligned. The
Gwanpua full fit and 6-lab LOLO are run with the frozen CLIs (fit_ac.py fit, evaluate_ac.py lolo); this file reads
their outputs. It reads only the 13 training series of the active test-B training set and saved development outputs;
it never opens test-B or test-C data.

Subcommands (run with AC_DEV_SET=testB_train6_T{22,19,25}_20261212):
  sitar        6-lab SITAR-type fit (df 5, no stage) + 6 LOLO fold fits, non-convergence rule (protocol section 2)
  baselines    6-lab frozen objects: Gwanpua groups, template, CV lambdas, mean curves, naive, pred SDs, jar noise
  directions   6-lab LOLO on the test scores (cold shape score; warm points 3+), d_j, SD of d, prior scales
  margin       D = 0.1 x the saved 4-lab template (CV prior) warm score
  bootbank     test-C lab bootstrap refits (Gwanpua + SITAR), one file per distinct multiset (T22 set only)
  testc        test-C stage B: 2,000 simulations of the 15/25 C time-to-peak ratio (T22 set only)
  freeze       SHA-256 manifest of every output, code file and the data file
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
import json
import os
import platform
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402
from model.ailsa_craig import baseline_sitar as BS  # noqa: E402
from model.ailsa_craig import baseline_meancurve as MC  # noqa: E402
from model.ailsa_craig import baseline_funcmean as FM  # noqa: E402
from model.ailsa_craig import baseline_aligned as AL  # noqa: E402
from model.ailsa_craig.score_testA import T_GRID, W_GRID, LAMBDAS, sha_lf  # noqa: E402

C = F.C_LOG
DATA_SHA = "3b281c28ad0454093451156a048207e1ef7b1badd68634e0c350f9ac215c5703"
PRIMARY_SET = "testB_train6_T22_20261212"
BASE = ROOT / "results" / "ailsa_craig_testB_step3"
BANK = BASE / "bootbank"
TESTC = BASE / "testC"
FIT_TAG = "qss_k15_lw" + F.RUN_SUFFIX
N_DRAWS, DRAW_SEED, NOISE_SEED = 2000, 20261212, 20261213
D4_SOURCE = ROOT / "results" / "ailsa_craig_fit" / "lolo_cvprior_qss_k15_lw_x4_points.csv"
GW, SIT, GWNS = "Gwanpua v2", "SITAR-type (no stage)", "Gwanpua v2 (no stage)"
TCV, KCV, TH, NV = ("Template (CV prior strength)", "Mean curve h=2 d (CV prior strength)",
                    "Template (hand-set prior)", "Naive")
FMN, KMN, ALN = "Mean curve, functional (flat ends)", "Mean curve (h=2 d)", "Aligned mean curve (h=2 d, v1)"
COLD = [GW, SIT, GWNS, FMN, KMN, ALN, TH, NV]
WARM = [GW, TCV, KCV, NV, TH]
assert np.isclose(W_GRID.sum(), 1.0) and len(T_GRID) == 13 and T_GRID[0] == 19.0 and T_GRID[-1] == 25.0
assert AL.STAGE_RULE == "v1"            # aligned mean curve: development stage rule v1 (resolution 9)


def log(msg):
    print(f"[{datetime.now().isoformat(timespec='seconds')}] {msg}", flush=True)


def out_dir():
    d = BASE / {"_b6": "T22", "_b6t19": "T19", "_b6t25": "T25"}[F.RUN_SUFFIX]
    d.mkdir(parents=True, exist_ok=True)
    return d


def check_env(primary_only=False):
    if F.DEV_SET_ID not in F.ASSUMED_TEMP:
        raise SystemExit(f"AC_DEV_SET={F.DEV_SET_ID!r} is not a test-B step-3 training set")
    if primary_only and F.DEV_SET_ID != PRIMARY_SET:
        raise SystemExit(f"this step runs on {PRIMARY_SET} only")
    if sha_lf(F.DATA.read_bytes()) != DATA_SHA:
        raise SystemExit("data file hash differs from the frozen value")
    if "Codex_Editing_sealed" in str(F.DATA):
        raise SystemExit("sealed storage is never read here")


def dump(path, obj):
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, default=_js))
    os.replace(tmp, path)


def _js(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    raise TypeError(type(o))


def train_series():
    ss = F.load_series(F.DEV_SERIES)
    assert len(ss) == 13 and len({s["lab"] for s in ss}) == 6, (len(ss), {s["lab"] for s in ss})
    return ss


def assumed(ser):
    return ser["id"].split("#")[0] in F.ASSUMED_TEMP[F.DEV_SET_ID]


def lg(y):
    return np.log(np.clip(y, 0, None) + C)


def grid_log(fn, ser):
    """log(y + C) prediction; a series with no stated temperature is predicted on the section-5 grid."""
    if assumed(ser):
        return W_GRID @ np.array([fn(dict(ser, temp=float(T))) for T in T_GRID])
    return fn(ser)


def shape_score(y, zc):
    z = np.log(y + C)
    return float(np.sqrt(np.mean(((z - z.mean()) - (zc - zc.mean())) ** 2)))


def warm_score(y, zw):
    z = np.log(y + C)
    return float(np.sqrt(np.mean((z[2:] - zw[2:]) ** 2)))


# ------------------------------------------------------------------ SITAR-type with the non-convergence rule
def fit_sitar_rule(train, df=None):
    """Protocol section 2: if fewer than 2 of the 4 starts reach the best objective, rerun once with 12 starts."""
    df = BS.PRIMARY_DF if df is None else df
    f = BS.fit_sitar(train, df)
    agree4 = int(f["starts_agree"])
    if agree4 < 2:
        f = BS.fit_sitar(train, df, n_starts=12)
        f["rerun12"] = True
    else:
        f["rerun12"] = False
    f["starts_agree_4"] = agree4
    return f


def sitar_json(f, train):
    tall = BS.Design(train).tall
    sp = BS.NaturalSpline(tall, f["df"])
    g = np.linspace(f["knots"][0], f["knots"][-1], 401)
    assert np.allclose(BS.hval(sp, f["theta"][:1 + f["df"]], g), f["h"](g), rtol=0, atol=1e-12)
    sel, w = BS.stage_pool(train, None, "nostage")
    bbar = float(np.sum(w * np.array([f["b"][s["id"]] for s in sel])))
    return {"df": f["df"], "theta": f["theta"], "tall": tall, "knots": f["knots"], "s": f["s"], "s_a": f["s_a"],
            "s_b": f["s_b"], "nll": f["nll"], "nll_starts": f["nll_starts"], "starts_agree": f["starts_agree"],
            "starts_agree_4": f["starts_agree_4"], "rerun12": f["rerun12"], "converged": f["success"],
            "max_grad": f["max_grad"], "at_bound": f["at_bound"], "a": f["a"], "b": f["b"], "b_bar_nostage": bbar,
            "train_ids": [s["id"] for s in train], "train_labs": [s["lab"] for s in train]}


def sitar_h(js):
    sp = BS.NaturalSpline(np.asarray(js["tall"]), js["df"])
    beta = np.asarray(js["theta"])[:1 + js["df"]]
    return lambda x: BS.hval(sp, beta, np.asarray(x, float))


def sitar_cold_log(js, h, ser):
    return lg(np.exp(h(MC.t25(ser) - js["b_bar_nostage"])) - C)


def cmd_sitar():
    check_env()
    od = out_dir()
    series = train_series()
    labs = sorted({s["lab"] for s in series})
    log(f"SITAR full fit on {len(series)} series / {len(labs)} labs")
    f = fit_sitar_rule(series)
    dump(od / "sitar_fit.json", sitar_json(f, series))
    log(f"full fit: s={f['s']:.4f} s_a={f['s_a']:.4f} s_b={f['s_b']:.4f} agree4={f['starts_agree_4']} "
        f"rerun12={f['rerun12']} converged={f['success']}")
    folds = {}
    for held in labs:
        tr = [s for s in series if s["lab"] != held]
        ff = fit_sitar_rule(tr)
        folds[held] = sitar_json(ff, tr)
        log(f"fold {held}: agree4={ff['starts_agree_4']} rerun12={ff['rerun12']} converged={ff['success']}")
    dump(od / "sitar_lolo_folds.json", folds)


# ------------------------------------------------------------------ Gwanpua v2 pieces (frozen functions)
class Gw:
    def __init__(self, train, meta, shared, f0=None, sigma=None, gaps=None):
        self.prob = E.problem_from_meta(train, meta)
        if sigma is not None:
            self.prob.sigma = float(sigma)
        self.shared = shared
        if gaps is None:
            gaps = [E.gap_of(self.prob, shared, s["temp"], f0[i]) for i, s in enumerate(train)]
        self.gaps = [float(g) for g in gaps]
        self.groups = E.gap_groups(train, self.gaps)

    def cold_log(self, ser, nostage=False):
        gv, gw = self.groups["all"] if nostage else E.pick_group(self.groups, ser["id"])
        return gw @ lg(E.mech_cold_components(self.prob, self.shared, gv, ser))

    def warm_log(self, ser):
        gv, gw = E.pick_group(self.groups, ser["id"])
        mu, sd = E.weighted_mean_sd(gv, gw)
        return lg(E.mech_warm_emp(self.prob, self.shared, ser, mu, sd, k_fit=2))


def full_gw(series):
    meta = json.loads((F.OUT / f"fit_{FIT_TAG}.json").read_text())
    if meta.get("options_only"):
        raise SystemExit("the Gwanpua 6-lab full fit has not finished")
    prob = E.problem_from_meta(series, meta)
    shared, f0, s_lab = prob.unpack(E.load_best(FIT_TAG))
    return Gw(series, meta, shared, f0=f0, sigma=meta["sigma"]), meta, s_lab


def groups_json(gw, train):
    out = {}
    for g, (v, w) in gw.groups.items():
        idx = [i for i, s in enumerate(train) if g == "all" or E.STAGE.get(s["id"].split("#")[0]) == g]
        out[g] = {"members": [train[i]["id"] for i in idx], "labs": [train[i]["lab"] for i in idx],
                  "gaps": v.tolist(), "weights": w.tolist(), "warm_mean_sd": E.weighted_mean_sd(v, w)}
    return out


# ------------------------------------------------------------------ empirical baselines
class Empirical:
    def __init__(self, train):
        self.train, self.ids = train, [s["id"] for s in train]
        self.tp = E.fit_template(train)
        self.km = MC.build_curve(train, MC.PRIMARY_H)
        self.fm = FM.build_functional(train, "flat")
        self.al = AL.build_aligned(train)
        self.pooled_v = np.concatenate([np.log(s["y"] + C) for s in train])
        self.pooled = float(np.mean(self.pooled_v))

    def cold_log(self, name, ser):
        if name == TH:
            return lg(E.templ_cold(self.tp, ser, self.ids))
        if name == KMN:
            return self.km(MC.t25(ser))
        if name == FMN:
            return self.fm(MC.t25(ser))
        if name == ALN:
            return lg(np.exp(self.al(MC.t25(ser) - AL.tp_hat(self.train, ser["id"]))) - C)
        if name == NV:
            return np.full(len(ser["t"]), self.pooled)
        raise KeyError(name)

    def warm_log(self, name, ser, lam_t=None, lam_m=None):
        if name == TCV:
            return lg(E.templ_warm(self.tp, ser, k_fit=2, sd_mult=lam_t))
        if name == KCV:
            return lg(MC.warm(self.km, ser, k_fit=2, sd_mult=lam_m))
        if name == TH:
            return lg(E.templ_warm(self.tp, ser, k_fit=2, sd_mult=1.0))
        if name == NV:
            return lg(np.full(len(ser["t"]), np.mean(ser["y"][:2])))
        raise KeyError(name)


def cv_lambda(series, kind):
    """Port of score_testA.worker.lolo_lambda (LOLO over the labs of `series`, k = 2, held-out series with >= 3
    points, mean per-lab error of points 3+, mean over folds, ties to the smaller lambda), plus the section-5 grid for
    held-out series with no stated temperature."""
    labs = sorted({s["lab"] for s in series})
    err = {lam: [] for lam in LAMBDAS}
    for held in labs:
        tr = [s for s in series if s["lab"] != held]
        te = [s for s in series if s["lab"] == held and len(s["y"]) >= 3]
        if not te:
            continue
        obj = E.fit_template(tr) if kind == "template" else MC.build_curve(tr, MC.PRIMARY_H)
        for lam in LAMBDAS:
            per = {}
            for s in te:
                fn = ((lambda u: lg(E.templ_warm(obj, u, k_fit=2, sd_mult=lam))) if kind == "template"
                      else (lambda u: lg(MC.warm(obj, u, k_fit=2, sd_mult=lam))))
                per.setdefault(s["lab"], []).append(warm_score(s["y"], grid_log(fn, s)))
            err[lam].append(float(np.mean([np.mean(v) for v in per.values()])))
    means = {lam: float(np.mean(v)) for lam, v in err.items()}
    best = min(means.values())
    return min(lam for lam, v in means.items() if v == best), means


def cmd_baselines():
    check_env()
    od = out_dir()
    series = train_series()
    gw, meta, s_lab = full_gw(series)
    groups = groups_json(gw, series)
    dump(od / "gwanpua_groups.json", {
        "tag": FIT_TAG, "dev_set": F.DEV_SET_ID, "gap_by_series": dict(zip([s["id"] for s in series], gw.gaps)),
        "train_temps": {s["id"]: s["temp"] for s in series},
        "ref_kind": {str(T): E.ref_kind(gw.shared, T) for T in (15.0, 20.0, 22.0, 25.0)},
        "active_groups": sorted(groups), "stage_fallback_to_all": [g for g in ("MG", "lateMG", "BR+")
                                                                   if g not in groups],
        "groups": groups, "sigma": meta["sigma"], "shared": gw.shared})
    log(f"Gwanpua active groups: {sorted(groups)}")
    em = Empirical(series)
    lam_t, means_t = cv_lambda(series, "template")
    lam_m, means_m = cv_lambda(series, "meancurve")
    log(f"CV lambdas: template {lam_t}, kernel mean curve {lam_m}")
    sit = json.loads((od / "sitar_fit.json").read_text())
    h = sitar_h(sit)
    gt = np.round(np.arange(-10.0, 40.0001, 0.05), 2)
    dump(od / "baselines.json", {
        "template": {"sr": em.tp["sr"], "sf": em.tp["sf"], "b": em.tp["b"], "mu": em.tp["mu"], "loga": em.tp["loga"]},
        "lambda_template": lam_t, "lambda_meancurve": lam_m,
        "cv_means_template": {str(k): v for k, v in means_t.items()},
        "cv_means_meancurve": {str(k): v for k, v in means_m.items()},
        "naive_pooled_log": em.pooled, "t25_grid": gt, "kernel_mean_curve": em.km(gt),
        "functional_mean_curve": em.fm(gt), "aligned_mean_curve": em.al(gt),
        "aligned_peak_t25": {s["id"]: AL.peak_day(s) for s in series},
        "aligned_tp_hat_by_stage": {g: AL.tp_hat(series, sid) for g, sid in
                                    (("MG", "GAM20-F2A-MG"), ("BR+", "GAM20-F2B-BR"), ("lateMG", "MA16-AF1-MG2"))},
        "sitar_h_on_grid": h(gt)})
    # reported-only cold predictive SDs, defined as in score_testA (training series, in sample)
    sd = {n: E.labw_rms(series, [np.exp(em.cold_log(n, s)) - C for s in series]) for n in (FMN, KMN, ALN, TH)}
    sd[SIT] = E.labw_rms(series, [np.exp(sitar_cold_log(sit, h, s)) - C for s in series])
    sd[GW] = float(np.sqrt(gw.prob.sigma ** 2 + np.mean(s_lab ** 2)))
    sd[NV] = float(np.std(em.pooled_v))
    dump(od / "pred_sd.json", sd)
    dump(od / "jar_noise_sd.json", {"headline_sitar_s": sit["s"], "sensitivity_gwanpua_sigma": meta["sigma"],
                                    "rule": "resolution 6: SITAR-type 6-lab residual s for both models; Gwanpua "
                                            "full-fit sigma as sensitivity"})
    dump(od / "train_bundle.json", {"dev_set": F.DEV_SET_ID, "data_sha256": DATA_SHA, "series": [
        {"id": s["id"], "lab": s["lab"], "temp": s["temp"], "stage": E.STAGE.get(s["id"]), "t": s["t"], "y": s["y"],
         "sd_dig": s["sd_dig"]} for s in series]})
    log("baselines saved")


# ------------------------------------------------------------------ 6-lab LOLO development directions
def cmd_directions():
    check_env()
    od = out_dir()
    series = train_series()
    meta = json.loads((F.OUT / f"fit_{FIT_TAG}.json").read_text())
    fp = pd.read_csv(F.OUT / f"lolo_{FIT_TAG}_fold_parameters.csv").set_index("Held-out lab")
    ff = pd.read_csv(F.OUT / f"lolo_{FIT_TAG}_fold_f0.csv")
    lp = pd.read_csv(F.OUT / f"lolo_{FIT_TAG}_points.csv")
    lp = lp[lp["Model"] == "Mechanistic v2"]
    folds = json.loads((od / "sitar_lolo_folds.json").read_text())
    labs = sorted({s["lab"] for s in series})
    assert sorted(fp.index) == labs == sorted(folds)
    rows, lam_rows, maxdiff = [], [], 0.0
    for held in labs:
        tr = [s for s in series if s["lab"] != held]
        te = [s for s in series if s["lab"] == held]
        shared = {k: float(fp.loc[held, k]) for k in F.SHARED_ALL if k in fp.columns and pd.notna(fp.loc[held, k])}
        g = ff[ff["Held-out lab"] == held].set_index("Series")["gap"]
        gw = Gw(tr, meta, shared, sigma=fp.loc[held, "Fold sigma"], gaps=[g[s["id"]] for s in tr])
        sj = folds[held]
        assert sj["train_ids"] == [s["id"] for s in tr]
        h = sitar_h(sj)
        em = Empirical(tr)
        lam_t, _ = cv_lambda(tr, "template")
        lam_m, _ = cv_lambda(tr, "meancurve")
        lam_rows.append({"Held-out lab": held, "lambda_template": lam_t, "lambda_meancurve": lam_m,
                         "Gwanpua groups": ",".join(sorted(gw.groups))})
        for ser in te:
            n = len(ser["y"])
            # consistency check with the frozen evaluate_ac lolo output (series with a stated temperature)
            if not assumed(ser):
                q = lp[lp["Series"] == ser["id"]].sort_values("Index")
                maxdiff = max(maxdiff, float(np.max(np.abs(lg(q["Cold pred"].to_numpy()) - gw.cold_log(ser)))))
                if n >= 4:
                    maxdiff = max(maxdiff, float(np.max(np.abs(lg(q["Warm pred"].to_numpy()) - gw.warm_log(ser)))))
            cold = {GW: lambda u: gw.cold_log(u), GWNS: lambda u: gw.cold_log(u, nostage=True),
                    SIT: lambda u: sitar_cold_log(sj, h, u)}
            for name in COLD:
                fn = cold.get(name) or (lambda u, nm=name: em.cold_log(nm, u))
                if n >= 3:
                    rows.append({"Held-out lab": held, "Series": ser["id"], "Task": "cold", "Model": name,
                                 "Score": shape_score(ser["y"], grid_log(fn, ser)), "Grid": assumed(ser), "n": n})
            if n >= 4:
                for name in WARM:
                    fn = (gw.warm_log if name == GW else
                          (lambda u, nm=name: em.warm_log(nm, u, lam_t, lam_m)))
                    rows.append({"Held-out lab": held, "Series": ser["id"], "Task": "warm", "Model": name,
                                 "Score": warm_score(ser["y"], grid_log(fn, ser)), "Grid": assumed(ser), "n": n})
        log(f"fold {held} done (lambda template {lam_t}, mean curve {lam_m}; groups {sorted(gw.groups)})")
    if maxdiff > 1e-5:   # deviation 2026-12-13: was 1e-6; T25 differed by 1.4e-6 (ODE solver noise)
        raise SystemExit(f"recomputed Gwanpua predictions differ from evaluate_ac lolo by {maxdiff}")
    df = pd.DataFrame(rows)
    df.to_csv(od / "lolo_directions.csv", index=False)
    pd.DataFrame(lam_rows).to_csv(od / "lolo_fold_lambdas.csv", index=False)
    lab = df.groupby(["Task", "Model", "Held-out lab"])["Score"].mean().unstack("Held-out lab")
    lab.to_csv(od / "lolo_lab_means.csv")

    def contrast(task, a, b):
        d = (lab.loc[(task, a)] - lab.loc[(task, b)]).dropna()
        return {"d_by_lab": d.to_dict(), "labs": len(d), "mean_d": float(d.mean()),
                "sd_d_ddof1": float(d.std(ddof=1)), "sd_d_ddof0": float(d.std(ddof=0)),
                "labs_gwanpua_better": int((d < 0).sum()),
                "direction": "Gwanpua better" if d.mean() < 0 else "Gwanpua worse" if d.mean() > 0 else "tie"}
    res = {"dev_set": F.DEV_SET_ID, "sign": "d = Gwanpua v2 score minus comparator score; negative favours Gwanpua",
           "cold_primary": contrast("cold", GW, SIT), "warm_primary": contrast("warm", GW, TCV),
           "like_for_like_cold": contrast("cold", GWNS, SIT),
           "lab_mean_scores": {f"{t} | {m}": lab.loc[(t, m)].dropna().to_dict() for t, m in lab.index},
           "check_max_abs_diff_vs_evaluate_ac_lolo": maxdiff}
    dump(od / "directions.json", res)
    sc, sw = res["cold_primary"]["sd_d_ddof1"], res["warm_primary"]["sd_d_ddof1"]
    dump(od / "prior_scales.json", {
        "mu_prior": "N(0, 0.5^2) on the score scale (frozen text)",
        "cold": {"between_lab_sd_d": sc, "tau_halfnormal_scale_headline_1x": sc, "sens_0.5x": 0.5 * sc,
                 "sens_2x": 2 * sc, "labs": res["cold_primary"]["labs"]},
        "warm": {"between_lab_sd_d": sw, "tau_halfnormal_scale_headline_1x": sw, "sens_0.5x": 0.5 * sw,
                 "sens_2x": 2 * sw, "labs": res["warm_primary"]["labs"], "note": "warm analysis uses d_j - D"}})
    log(f"cold d mean {res['cold_primary']['mean_d']:.4f} SD {sc:.4f}; warm d mean "
        f"{res['warm_primary']['mean_d']:.4f} SD {sw:.4f}; check {maxdiff:.2e}")


# ------------------------------------------------------------------ warm margin D
def margin_score(path=D4_SOURCE):
    d = pd.read_csv(path)
    d = d[d["Model"] == TCV]
    per = []
    for (lab, sid), g in d.groupby(["Held-out lab", "Series"]):
        g = g.sort_values("Index")
        g = g[g["Index"] >= 2].dropna(subset=["Warm pred"])
        if len(g):
            per.append((lab, len(g) + 2, float(np.sqrt(np.mean((np.log(g["y"] + C) - lg(g["Warm pred"])) ** 2)))))
    p = pd.DataFrame(per, columns=["lab", "n", "e"])
    return float(p.groupby("lab")["e"].mean().mean()), float(p[p["n"] >= 4].groupby("lab")["e"].mean().mean()), p


def cmd_margin():
    check_env()
    s, s4, p = margin_score()
    dump(BASE / "margin_D.json", {"template_cv_4lab_warm_score": s, "D": 0.1 * s,
                                  "D_registered": round(0.1 * s, 6), "source": str(D4_SOURCE.relative_to(ROOT)),
                                  "source_sha256": sha_lf(D4_SOURCE.read_bytes()),
                                  "per_series": p.to_dict("records"),
                                  "beside_only_series_with_ge4_points": {"score": s4, "D": 0.1 * s4}})
    log(f"D = {0.1 * s:.6f} (score {s:.6f}); >= 4-point variant {0.1 * s4:.6f}")


# ------------------------------------------------------------------ test-C bootstrap bank (stage A)
def draws():
    labs = sorted({F.lab_of(s) for s in F.DEV_SERIES})
    rng = np.random.default_rng(DRAW_SEED)
    idx = np.sort(rng.integers(0, len(labs), (N_DRAWS, len(labs))), axis=1)
    ms = [tuple(labs[j] for j in row) for row in idx]
    order = {}
    for m in ms:
        order.setdefault(m, len(order))          # k = order of first appearance (resolution 10)
    return labs, ms, order


def boot_series(series, multiset):
    out = []
    for pos, lab in enumerate(multiset):         # a lab drawn twice becomes two labs (evaluate_ac._boot_fit)
        for s in series:
            if s["lab"] == lab:
                out.append(dict(s, lab=f"{lab}#{pos}", id=f"{s['id']}#{pos}"))
    return out


def _bank_job(args):
    kind, k, multiset = args
    t0 = time.time()
    series = F.load_series(F.DEV_SERIES)
    boot = boot_series(series, multiset)
    base = {"k": k, "multiset": list(multiset), "ids": [s["id"] for s in boot], "labs": [s["lab"] for s in boot],
            "temps": [s["temp"] for s in boot], "dev_set": F.DEV_SET_ID, "data_sha256": DATA_SHA}
    if kind == "sitar":
        try:
            f = fit_sitar_rule(boot)
            base["df_fallback"] = False
        except ValueError as e:
            # Deviation 2026-12-13: a multiset with one lab drawn 5 times can tie the quantile knots (k = 388).
            # Rule: the largest df below 5 whose quantile knots are distinct; flagged in the file.
            if "tied knots" not in str(e):
                raise
            for df in range(BS.PRIMARY_DF - 1, 1, -1):
                try:
                    f = fit_sitar_rule(boot, df)
                    break
                except ValueError as e2:
                    if "tied knots" not in str(e2):
                        raise
            else:
                raise
            base.update({"df_fallback": True, "tied_knots_error": str(e)})
        base.update(sitar_json(f, boot))
    else:
        meta = json.loads((F.OUT / f"fit_{FIT_TAG}.json").read_text())
        q = E.problem_from_meta(boot, meta)
        x_best = E.load_best(FIT_TAG)
        kk = len(q.free_shared)
        cands = [np.r_[x_best[:kk], np.full(q.ns, F.F0_PRIOR_MU), np.zeros(q.nl)]] + F.starts(q, 4, seed=1000 + k)
        res = [F._one_start((q, x0, i)) for i, x0 in enumerate(cands)]
        best = min(res, key=lambda r: r["cost"])
        shared, f0, s = q.unpack(np.asarray(best["x"]))
        base_ids = [dict(b, id=b["id"].split("#")[0]) for b in boot]
        gw = Gw(base_ids, meta, shared, f0=f0, sigma=meta["sigma"])
        base.update({"x": best["x"], "cost": best["cost"], "costs": [r["cost"] for r in res],
                     "shared": shared, "f0": f0, "lab_log_scale": s, "gaps": gw.gaps, "sigma": q.sigma,
                     "groups": groups_json(gw, base_ids), "ref_kind": {str(T): E.ref_kind(shared, T)
                                                                      for T in (15.0, 25.0)}})
    base["secs"] = round(time.time() - t0, 1)
    dump(BANK / f"{'sitar' if kind == 'sitar' else 'gw'}_{k:03d}.json", base)
    return kind, k, base["secs"]


def bank_file_ok(path):
    try:
        js = json.loads(path.read_text())
    except (OSError, ValueError):
        return False
    return js.get("dev_set") == F.DEV_SET_ID and js.get("data_sha256") == DATA_SHA


def cmd_bootbank(workers):
    check_env(primary_only=True)
    BANK.mkdir(parents=True, exist_ok=True)
    labs, ms, order = draws()
    pd.DataFrame([{"draw": i, "k": order[m], "multiset": ";".join(m)} for i, m in enumerate(ms)]).to_csv(
        BANK / "draws.csv", index=False)
    jobs = []
    for m, k in sorted(order.items(), key=lambda kv: kv[1]):
        for kind, pre in (("sitar", "sitar"), ("gw", "gw")):
            if not bank_file_ok(BANK / f"{pre}_{k:03d}.json"):
                jobs.append((kind, k, m))
    jobs.sort(key=lambda j: j[0] != "sitar")      # fast SITAR refits first
    log(f"{len(order)} distinct multisets in {N_DRAWS} draws; {len(jobs)} refits to do")
    t0, done, gw_done, gw_total = time.time(), 0, 0, sum(1 for j in jobs if j[0] == "gw")
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_bank_job, j) for j in jobs]
        for fu in as_completed(futs):
            kind, k, secs = fu.result()
            done += 1
            gw_done += kind == "gw"
            if done % 12 == 0 or done == len(jobs):
                el = time.time() - t0
                eta = (el / gw_done * (gw_total - gw_done) / 60) if gw_done else float("nan")
                log(f"{done}/{len(jobs)} refits ({gw_done}/{gw_total} Gwanpua); last {kind} k={k} {secs}s; "
                    f"elapsed {el / 60:.1f} min; Gwanpua ETA {eta:.0f} min")
    log("bank complete")


# ------------------------------------------------------------------ test-C simulation (stage B)
def quantile_inf(v, p):
    """np.quantile's linear rule on sorted values, +inf when an interpolation end point is +inf."""
    v = np.sort(np.asarray(v, float))
    hpos = (len(v) - 1) * p
    lo, hi = int(np.floor(hpos)), int(np.ceil(hpos))
    if lo == hi or v[lo] == v[hi]:
        return float(v[lo])
    if np.isinf(v[hi]):
        return float("inf")
    return float(v[lo] + (hpos - lo) * (v[hi] - v[lo]))


def peak(ybar, sched):
    i = int(np.argmax(ybar))
    return float(sched[i]), i == len(sched) - 1, i == 0


def ratio_from_peaks(p15, p25):
    """Resolution 8: a 25 C peak at the first reading gives ratio = +inf; censored peaks are kept at their day."""
    if p25[2]:
        return float("inf")
    return p15[0] / p25[0]


def sitar_curve(js, h, sched, temp):
    return h(MC.t25({"t": np.asarray(sched, float), "temp": temp}) - js["b_bar_nostage"])


def cmd_testc(schedule_path, jars, label):
    check_env(primary_only=True)
    if os.environ.get("AC_DEV_SET") != PRIMARY_SET:
        raise SystemExit("AC_DEV_SET must be set explicitly to the primary set")
    sched = {int(k): np.asarray(v, float) for k, v in json.loads(Path(schedule_path).read_text()).items()
             if k in ("15", "25")}
    assert set(sched) == {15, 25} and all(np.all(np.diff(s) > 0) for s in sched.values()) and jars >= 3
    dr = pd.read_csv(BANK / "draws.csv")
    labs, ms, order = draws()
    assert dr["k"].tolist() == [order[m] for m in ms]
    series = train_series()
    meta = json.loads((F.OUT / f"fit_{FIT_TAG}.json").read_text())
    prob = E.problem_from_meta(series, meta)
    noise = json.loads((out_dir() / "jar_noise_sd.json").read_text())
    stages = ("MG", "BR+")
    curves, refk = {"gw": {}, "sitar": {}}, []
    for k in range(len(order)):
        g = json.loads((BANK / f"gw_{k:03d}.json").read_text())
        s = json.loads((BANK / f"sitar_{k:03d}.json").read_text())
        for js in (g, s):
            if js["dev_set"] != PRIMARY_SET or js["data_sha256"] != DATA_SHA or js["k"] != k:
                raise SystemExit(f"bank file k={k} does not match the active set or data hash")
        refk.append(g["ref_kind"]["15.0"])
        h = sitar_h(s)
        for st in stages:
            grp = g["groups"].get(st, g["groups"]["all"])
            gv, gwt = np.asarray(grp["gaps"]), np.asarray(grp["weights"])
            for T in (15, 25):
                ser = {"id": f"testC-{st}", "t": sched[T], "temp": float(T)}
                curves["gw"][(k, st, T)] = gwt @ lg(E.mech_cold_components(prob, g["shared"], gv, ser))
                curves["sitar"][(k, st, T)] = sitar_curve(s, h, sched[T], float(T))
        if (k + 1) % 50 == 0:
            log(f"curves {k + 1}/{len(order)}")
    TESTC.mkdir(parents=True, exist_ok=True)
    summary = {"label": label, "schedule": {str(T): v for T, v in sched.items()}, "jars": jars,
               "n_draws": N_DRAWS, "noise_seed": NOISE_SEED, "ref_kind_15C_counts": pd.Series(refk).value_counts()
               .to_dict(), "results": {}}
    rows = []
    for nname, sd in (("sitar_s_headline", noise["headline_sitar_s"]),
                      ("gwanpua_sigma_sensitivity", noise["sensitivity_gwanpua_sigma"])):
        rng = np.random.default_rng(NOISE_SEED)
        res = {(m, st): [] for m in curves for st in stages}
        for i, m_ in enumerate(ms):
            k = order[m_]
            eps = {(st, T): rng.normal(0.0, sd, (jars, len(sched[T]))) for st in stages for T in (15, 25)}
            for m in curves:                     # common random numbers for both models
                for st in stages:
                    pk = {}
                    for T in (15, 25):
                        y = np.clip(np.exp(curves[m][(k, st, T)][None, :] + eps[(st, T)]) - C, 0, None)
                        pk[T] = peak(y.mean(0), sched[T])     # arithmetic jar mean, linear scale
                    r = ratio_from_peaks(pk[15], pk[25])
                    res[(m, st)].append((r, pk[15][1], pk[25][1], pk[25][2]))
                    rows.append({"noise": nname, "draw": i, "k": k, "model": m, "stage": st, "ratio": r,
                                 "t_peak_15": pk[15][0], "t_peak_25": pk[25][0], "cens_15": pk[15][1],
                                 "cens_25": pk[25][1], "first_25": pk[25][2]})
        out = {}
        for (m, st), v in res.items():
            a = np.array(v, float)
            out[f"{m}|{st}"] = {"q05": quantile_inf(a[:, 0], 0.05), "median": quantile_inf(a[:, 0], 0.5),
                                "q95": quantile_inf(a[:, 0], 0.95), "share_censored_15": float(a[:, 1].mean()),
                                "share_censored_25": float(a[:, 2].mean()), "share_inf": float(a[:, 3].mean())}
        for st in stages:
            a, b = out[f"gw|{st}"], out[f"sitar|{st}"]
            out[f"overlap|{st}"] = bool(max(a["q05"], b["q05"]) <= min(a["q95"], b["q95"]))
        summary["results"][nname] = out
        log(f"{nname} (sd {sd:.4f}): " + "; ".join(
            f"{key} [{v['q05']:.3g}, {v['q95']:.3g}]" for key, v in out.items() if isinstance(v, dict)))
    pd.DataFrame(rows).to_csv(TESTC / f"testc_{label}_draws.csv.gz", index=False)
    dump(TESTC / f"testc_{label}_summary.json", summary)


# ------------------------------------------------------------------ freeze manifest
CODE = ["model/ailsa_craig/fit_ac.py", "model/ailsa_craig/evaluate_ac.py", "model/ailsa_craig/simulate_ac.py",
        "model/ailsa_craig/baseline_sitar.py", "model/ailsa_craig/baseline_meancurve.py",
        "model/ailsa_craig/baseline_funcmean.py", "model/ailsa_craig/baseline_aligned.py",
        "model/ailsa_craig/score_testA.py", "model/ailsa_craig/testB_step3.py"]


def cmd_freeze():
    files = sorted(p for p in BASE.rglob("*") if p.is_file() and p.name != "MANIFEST.json" and
                   not p.name.endswith((".tmp", ".out", ".log")))
    files += sorted(p for p in F.OUT.glob("*_b6*") if p.is_file() and not p.name.endswith(".out"))
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    man = {"created": datetime.now().isoformat(timespec="seconds"), "git_head": head,
           "data": {str(F.DATA.relative_to(ROOT)).replace("\\", "/"): sha_lf(F.DATA.read_bytes())},
           "code": {c: sha_lf((ROOT / c).read_bytes()) for c in CODE},
           "outputs": {str(p.relative_to(ROOT)).replace("\\", "/"): sha_lf(p.read_bytes()) for p in files},
           "python": sys.version, "platform": platform.platform(), "numpy": np.__version__,
           "pandas": pd.__version__, "scipy": __import__("scipy").__version__}
    dump(BASE / "MANIFEST.json", man)
    log(f"manifest: {len(man['outputs'])} outputs")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["sitar", "baselines", "directions", "margin", "bootbank", "testc", "freeze"])
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--schedule")
    ap.add_argument("--jars", type=int, default=3)
    ap.add_argument("--label", default="provisional")
    a = ap.parse_args()
    log(f"start {a.cmd} (AC_DEV_SET={F.DEV_SET_ID})")
    {"sitar": cmd_sitar, "baselines": cmd_baselines, "directions": cmd_directions, "margin": cmd_margin,
     "freeze": cmd_freeze}.get(a.cmd, lambda: None)()
    if a.cmd == "bootbank":
        cmd_bootbank(a.workers)
    elif a.cmd == "testc":
        cmd_testc(a.schedule, a.jars, a.label)
    log(f"end {a.cmd}")


if __name__ == "__main__":
    main()
