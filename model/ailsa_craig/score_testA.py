"""Test-A scoring script (written 2026-12-06 after the protocol freeze; AI-written, Claude).

Implements docs/ailsa_craig_testA_protocol_FROZEN_20261206.md (freeze commit 04cc251) and nothing else. Written
from the frozen protocol alone; test-A ethylene values were not opened while writing it (only metadata: IDs,
times, time origins). Frozen model code (fit_ac, evaluate_ac, simulate_ac, baseline_meancurve, baseline_funcmean)
is imported unchanged; nothing is refitted, re-tuned or re-selected from test-A values.

Modes
  --dry-run-dev    CODE CHECK ONLY: the same pipeline on the development series (in-sample, models fitted on those
                   same series). Never reads test A. Output: results/ailsa_craig_testA/dryrun_dev/. Not a result.
  --score-test-a   SCORING (once). Before reading any test-A value it checks: the frozen protocol's SHA-256 at the
                   freeze commit; that every frozen code file and this script match the SHA-256 recorded in
                   docs/ailsa_craig_protocol_hashes.md (content with LF line ends, as committed); and that
                   results/ailsa_craig_testA/SCORED.lock does not exist. It then creates the lock (exclusive) and
                   scores both development sets (primary 4-lab, then the 5-lab sensitivity row). Output:
                   results/ailsa_craig_testA/scored/ (per-series scores, cluster table, verdicts, log).

Implementation choices where the protocol is not explicit (fixed here, before scoring):
  1. Temperature grid 19.0, 19.5, ..., 25.0 C, weights = normal density (mean 22, SD 1.5) normalised over the grid;
     each model's prediction is the weighted mean of log(y + 0.1) over the grid (warm fits are redone at each T).
  2. Gwanpua v2 = the full-data fit on the development set (tag qss_k15_lw{sfx}); gaps = logit f0 - reference at each
     development series' temperature (evaluate_ac.gap_of); groups by start stage (evaluate_ac.gap_groups, lab-equal
     weights). Cold: lab-weighted mean over the group's gaps on the log scale (as the LOLO "Mechanistic v2"); lab scale
     1. Warm: evaluate_ac.mech_warm_emp with the group's weighted mean / SD (floor 0.5), multiplier 1, k = 2.
  3. "CV prior strength" multipliers: leave-one-lab-out over the development labs of the set (k = 2, mean per-lab
     error), the development grid of stage5_cv.LAMBDAS (copied below so the script depends only on hashed code),
     chosen separately for the template and the kernel mean curve ("as for the
     template" read as the same procedure); ties go to the smaller multiplier.
  4. Functional mean curve: cold only (the protocol gives it no warm priors).
  5. Start stages: as in the protocol table and evaluate_ac.STAGE; CHY24-F1F-20H / -15H have a breaker time origin
     (metadata), so BR+ like CHY24-F1F-30H (bug-fix-3 rule).
  6. Reported-only metrics: cold CRPS under a Gaussian mixture over the temperature grid (weights as in 1; component
     SD = the model's lab-weighted residual RMS of its cold predictions on the development series); peak-day error
     (25 C-equivalent days at the assumed 22 C) and log peak-height ratio from the grid-averaged dense prediction.
  7. Direction: diff = Gwanpua score - comparator score (positive = Gwanpua worse), per cluster (BTI network = mean
     of BAR12, CHY24-30H, GAR24 series scores; Huazhong = WAN14). A cluster "points the same way as development" if
     the sign of diff equals the development sign (a zero difference does not). Development directions are those
     in protocol section 5 (plus the pre-specified bars: Gwanpua was worse than the hand-set template, warm, and
     than the kernel mean curve h = 2 d, cold). The 5-lab row uses the same signs; they were checked to hold on the
     5-lab development summaries (cold Gwanpua 1.161 vs naive 0.878; warm 0.818 vs 1.302).
  8. The frozen rule compares cold test-A shape scores with development directions on absolute log-RMSE (protocol
     section 5). Development directions on the shape score itself differ for some comparisons (Gwanpua was better
     than naive on development shape score), so verdicts.csv also carries a "development direction (shape score)"
     column and the development shape scores; the frozen "Result" column is unchanged by it.
Review fixes (independent review of this script, 2026-12-06, before hashing): the worker refuses to read test A
without the one-time token written into the lock by the guarded run; fit JSONs, the data folder and the LOLO point
files are verified against the freeze commit; the hashes file, protocol and code must be committed and pushed and
the freeze commit an ancestor of HEAD (protocol step 1 "check out the frozen commit" is applied as "check out the
script's commit, which descends from 04cc251, and verify the frozen files' hashes"); a second run is refused if
scored/ holds any file or is tracked; test-A metadata (IDs, times, point counts; no ethylene values) is checked
before the lock is taken; the lock is committed at once; missing or non-finite scores give "Not evaluable"; cold
CRPS uses the development predictive definitions; naive peak metrics are NaN; observed values are not clipped.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import hashlib
import secrets
import json
import os
import re
import subprocess
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUTROOT = ROOT / "results" / "ailsa_craig_testA"
PROTOCOL = "docs/ailsa_craig_testA_protocol_FROZEN_20261206.md"
FREEZE_COMMIT = "04cc2514636f217fc137240079440480497ea30f"
PROTOCOL_SHA = "b1d1002701a09b2bc176e9f0c28f238ed785c46acf89131c64816ccc9014d2f9"
HASHES = ROOT / "docs" / "ailsa_craig_protocol_hashes.md"
FROZEN_FITS = ["results/ailsa_craig_fit/fit_qss_k15_lw_x4.json", "results/ailsa_craig_fit/fit_qss_k15_lw_x4_best_x.json",
               "results/ailsa_craig_fit/fit_qss_k15_lw_scr.json", "results/ailsa_craig_fit/fit_qss_k15_lw_scr_best_x.json"]
FROZEN_PATHS = ["data/experimental/ailsa_craig/"] + [f"results/ailsa_craig_fit/{f}" for f in (
    "lolo_qss_k15_lw_x4_points.csv", "lolo_qss_k15_lw_scr_points.csv", "lolo_funcmean_x4_points.csv",
    "lolo_funcmean_scr_points.csv", "lolo_meancurve_x4_points.csv", "lolo_meancurve_scr_points.csv")]
EXPECTED_TIMES = {"BAR12-F4B-AC": list(range(1, 11)), "CHY24-F1F-30H": [0, 5, 10, 15], "GAR24-F4B-C": [1, 2, 3, 4],
                  "WAN14-F5B-AC": [0, 3, 6, 9, 12, 15], "CHY24-F1F-20H": [0, 5, 10, 15], "CHY24-F1F-15H": [0, 5, 10, 15]}
TOKEN_ENV = "AC_TESTA_TOKEN"
FROZEN_CODE = ["model/ailsa_craig/fit_ac.py", "model/ailsa_craig/evaluate_ac.py", "model/ailsa_craig/simulate_ac.py",
               "model/ailsa_craig/baseline_meancurve.py", "model/ailsa_craig/baseline_funcmean.py"]
SELF = "model/ailsa_craig/score_testA.py"
SETS = [("screened_x4_20261205", "_x4", "4-lab (primary)"), ("screened_20261205", "_scr", "5-lab (sensitivity)")]
HEADLINE = ["BAR12-F4B-AC", "CHY24-F1F-30H", "GAR24-F4B-C", "WAN14-F5B-AC"]
SECONDARY = ["CHY24-F1F-20H", "CHY24-F1F-15H"]
CLUSTER = {"BAR12-F4B-AC": "BTI network", "CHY24-F1F-30H": "BTI network", "GAR24-F4B-C": "BTI network",
           "WAN14-F5B-AC": "Huazhong"}
STAGE_TEST = {"BAR12-F4B-AC": "MG", "CHY24-F1F-30H": "BR+", "GAR24-F4B-C": "BR+", "WAN14-F5B-AC": "BR+",
              "CHY24-F1F-20H": "BR+", "CHY24-F1F-15H": "BR+"}
T_GRID = np.round(np.arange(19.0, 25.0001, 0.5), 2)
W_GRID = norm.pdf(T_GRID, 22.0, 1.5) / norm.pdf(T_GRID, 22.0, 1.5).sum()
ASSUMED_T = 22.0
# (task, comparator, development sign of Gwanpua - comparator, role)
COMPARISONS = [("warm", "Template (CV prior strength)", +1, "best development baseline"),
               ("warm", "Naive", -1, "naive"),
               ("warm", "Template (hand-set prior)", +1, "pre-specified bar (reported beside)"),
               ("cold", "Mean curve, functional (flat ends)", +1, "best development baseline"),
               ("cold", "Naive", +1, "naive"),
               ("cold", "Mean curve (h=2 d)", +1, "pre-specified bar (reported beside)")]
GW = "Gwanpua v2"
LAMBDAS = (0.03125, 0.0625, 0.125, 0.25, 0.5, 1.0, 2.0, 4.0)     # = stage5_cv.LAMBDAS (development CV grid)


def lab_err(series, preds, C, start=2):
    """Mean over labs of the mean series log-RMSE on points start+ (= stage5_cv.lab_err)."""
    per = {}
    for s, yh in zip(series, preds):
        e = np.sqrt(np.mean((np.log(s["y"][start:] + C) - np.log(np.clip(yh[start:], 0, None) + C)) ** 2))
        per.setdefault(s["lab"], []).append(e)
    return float(np.mean([np.mean(v) for v in per.values()]))


# ------------------------------------------------------------------ guards
def sha_lf(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def recorded_hashes():
    out = {}
    for line in HASHES.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*`([^`]+)`[^|]*\|\s*`([0-9a-f]{64})`\s*\|", line)
        if m:
            out.setdefault(m.group(1), set()).add(m.group(2))
    return out


def _git(*args, check=True):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=check)


def check_metadata():
    """Test-A IDs, times and point counts from the metadata columns only (ethylene values are not read)."""
    from model.ailsa_craig import fit_ac as F
    d = pd.read_csv(F.DATA, encoding="utf-8-sig", usecols=["Dataset ID", "Time (days)"])
    for sid, times in EXPECTED_TIMES.items():
        t = sorted(d.loc[d["Dataset ID"] == sid, "Time (days)"].astype(float).tolist())
        if t != [float(x) for x in times]:
            raise SystemExit(f"{sid}: times {t} differ from the protocol table {times}")


def check_guards():
    blob = subprocess.run(["git", "show", f"{FREEZE_COMMIT}:{PROTOCOL}"], cwd=ROOT, capture_output=True, check=True).stdout
    if sha_lf(blob) != PROTOCOL_SHA:
        raise SystemExit("frozen protocol hash does not match")
    if sha_lf((ROOT / PROTOCOL).read_bytes()) != PROTOCOL_SHA:
        raise SystemExit("working copy of the frozen protocol differs from the frozen file")
    if _git("merge-base", "--is-ancestor", FREEZE_COMMIT, "HEAD", check=False).returncode != 0:
        raise SystemExit("the freeze commit is not an ancestor of HEAD")
    if _git("diff", "--quiet", "HEAD", "--", "docs/ailsa_craig_protocol_hashes.md", PROTOCOL, "model/ailsa_craig/",
            check=False).returncode != 0:
        raise SystemExit("hashes file, protocol or model code has uncommitted changes")
    if _git("merge-base", "--is-ancestor", "HEAD", "origin/ailsa-craig-tomato", check=False).returncode != 0:
        raise SystemExit("HEAD is not pushed to origin/ailsa-craig-tomato (protocol step 0)")
    rec = recorded_hashes()
    for p in FROZEN_CODE + FROZEN_FITS + [SELF]:
        h = sha_lf((ROOT / p).read_bytes())
        if h not in rec.get(p, set()):
            raise SystemExit(f"{p}: SHA-256 {h} is not recorded in {HASHES.name}; refusing to score")
    if _git("diff", "--quiet", FREEZE_COMMIT, "--", *FROZEN_PATHS, check=False).returncode != 0:
        raise SystemExit("data folder or LOLO point files differ from the freeze commit")
    check_metadata()
    scored = OUTROOT / "scored"
    if (scored.exists() and any(scored.iterdir())) or _git("ls-files", str(scored.relative_to(ROOT))).stdout.strip():
        raise SystemExit(f"{scored} already holds files or is tracked: test A is scored once")
    scored.mkdir(parents=True, exist_ok=True)
    lock = scored / "SCORED.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise SystemExit(f"test A was already scored ({lock}); it is scored once")
    head = _git("rev-parse", "HEAD").stdout.strip()
    token = secrets.token_hex(16)
    os.write(fd, json.dumps({"started": datetime.now().isoformat(timespec="seconds"), "git_head": head,
                             "script_sha256": sha_lf((ROOT / SELF).read_bytes()), "token": token}).encode())
    os.close(fd)
    rel = str(lock.relative_to(ROOT))
    _git("add", "--", rel)
    _git("-c", "user.name=David Cui", "-c", "user.email=connor-cui@users.noreply.github.com", "commit", "-q",
         "-m", "Ailsa Craig test A: scoring started, lock taken (automatic)",
         "-m", "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", "--", rel)
    subprocess.run(["git", "push", "-q", "origin", "ailsa-craig-tomato"], cwd=ROOT,
                   env=dict(os.environ, GIT_TERMINAL_PROMPT="0"), check=False)
    return head, token


def check_token():
    lock = OUTROOT / "scored" / "SCORED.lock"
    if not lock.exists() or json.loads(lock.read_text()).get("token") != os.environ.get(TOKEN_ENV):
        raise SystemExit("score-mode worker refused: run score_testA.py --score-test-a (guards and lock)")


# ------------------------------------------------------------------ worker: one development set
def worker(mode, out_dir):
    if mode != "dry":
        check_token()
    from model.ailsa_craig import fit_ac as F
    from model.ailsa_craig import evaluate_ac as E
    from model.ailsa_craig import baseline_meancurve as MC
    from model.ailsa_craig import baseline_funcmean as FM
    C = F.C_LOG
    for sid, st in STAGE_TEST.items():
        E.STAGE.setdefault(sid, st)                 # in-process only; the frozen file is not changed
        assert E.STAGE[sid] == st, sid
    dev = F.load_series(F.DEV_SERIES)
    tag = "qss_k15_lw" + F.RUN_SUFFIX
    meta = json.loads((F.OUT / f"fit_{tag}.json").read_text())
    if meta.get("options_only"):
        raise SystemExit(f"fit_{tag}.json is not a full fit")
    prob = E.problem_from_meta(dev, meta)
    shared, f0, s_lab = prob.unpack(E.load_best(tag))
    gaps = [E.gap_of(prob, shared, s["temp"], f0[i]) for i, s in enumerate(dev)]
    groups = E.gap_groups(dev, gaps)
    tp = E.fit_template(dev)
    dev_ids = [s["id"] for s in dev]
    km = MC.build_curve(dev, MC.PRIMARY_H)
    fm = FM.build_functional(dev, "flat")
    pooled_v = np.concatenate([np.log(s["y"] + C) for s in dev])
    pooled = float(np.mean(pooled_v))

    # CV prior strength: leave-one-lab-out over the development labs (k = 2), template and kernel mean curve
    def lolo_lambda(kind):
        labs = sorted({s["lab"] for s in dev})
        err = {lam: [] for lam in LAMBDAS}
        for held in labs:
            tr = [s for s in dev if s["lab"] != held]
            te = [s for s in dev if s["lab"] == held and len(s["y"]) >= 3]
            if not te:
                continue
            obj = E.fit_template(tr) if kind == "template" else MC.build_curve(tr, MC.PRIMARY_H)
            for lam in LAMBDAS:
                pr = [E.templ_warm(obj, s, k_fit=2, sd_mult=lam) if kind == "template"
                      else MC.warm(obj, s, k_fit=2, sd_mult=lam) for s in te]
                err[lam].append(lab_err(te, pr, C))
        means = {lam: float(np.mean(v)) for lam, v in err.items()}
        best = min(means.values())
        return min(lam for lam, v in means.items() if v == best), means
    lam_t, means_t = lolo_lambda("template")
    lam_m, means_m = lolo_lambda("meancurve")

    def lg(y):
        return np.log(np.clip(y, 0, None) + C)

    def cold_log(name, ser):
        """log(y + C) cold prediction at ser['temp'] (and ser['t'])."""
        if name == GW:
            gv, gw = E.pick_group(groups, ser["id"])
            return gw @ lg(E.mech_cold_components(prob, shared, gv, ser))
        if name == "Template (hand-set prior)":
            return lg(E.templ_cold(tp, ser, dev_ids))
        if name == "Mean curve (h=2 d)":
            return km(MC.t25(ser))
        if name == "Mean curve, functional (flat ends)":
            return fm(MC.t25(ser))
        if name == "Naive":
            return np.full(len(ser["t"]), pooled)
        raise KeyError(name)

    def warm_log(name, ser):
        if name == GW:
            gv, gw = E.pick_group(groups, ser["id"])
            mu, sd = E.weighted_mean_sd(gv, gw)
            return lg(E.mech_warm_emp(prob, shared, ser, mu, sd, k_fit=2))
        if name == "Template (hand-set prior)":
            return lg(E.templ_warm(tp, ser, k_fit=2, sd_mult=1.0))
        if name == "Template (CV prior strength)":
            return lg(E.templ_warm(tp, ser, k_fit=2, sd_mult=lam_t))
        if name == "Mean curve h=2 d (CV prior strength)":
            return lg(MC.warm(km, ser, k_fit=2, sd_mult=lam_m))
        if name == "Naive":
            return lg(np.full(len(ser["t"]), np.mean(ser["y"][:2])))
        raise KeyError(name)
    COLD = [GW, "Mean curve, functional (flat ends)", "Mean curve (h=2 d)", "Template (hand-set prior)", "Naive"]
    WARM = [GW, "Template (CV prior strength)", "Template (hand-set prior)", "Mean curve h=2 d (CV prior strength)",
            "Naive"]
    # reported-only predictive SDs, as in development (evaluate_ac._lolo_fold, baseline_meancurve/funcmean):
    # Gwanpua v2 = mixture over gaps with SD sqrt(sigma^2 + mean s^2); naive = SD of pooled log values;
    # template and mean curves = lab-weighted cold residual RMS on the development series
    sd_cold = {n: E.labw_rms(dev, [np.exp(cold_log(n, s)) - C for s in dev]) for n in COLD}
    sd_cold[GW] = float(np.sqrt(prob.sigma ** 2 + np.mean(s_lab ** 2)))
    sd_cold["Naive"] = float(np.std(pooled_v))

    if mode == "dry":
        targets = [dict(s, cluster=f"dev:{s['lab']}") for s in dev]
    else:
        targets = [dict(s, cluster=CLUSTER.get(s["id"], "secondary"))
                   for s in F.load_series(HEADLINE + SECONDARY, default_temp=ASSUMED_T)]
    rows, preds = [], []
    for ser in targets:
        y, n = ser["y"], len(ser["y"])
        z = np.log(y + C)                                            # observed values are not clipped
        sers = [dict(ser, temp=float(T)) for T in T_GRID]          # dry run uses the same grid (code check)
        tt = np.linspace(0, float(ser["t"].max()) + 2.0, 300)
        for name in COLD:
            comps = np.array([cold_log(name, s) for s in sers])          # grid x times
            zc = W_GRID @ comps
            shape = float(np.sqrt(np.mean(((z - z.mean()) - (zc - zc.mean())) ** 2)))
            absr = float(np.sqrt(np.mean((z - zc) ** 2)))
            if name == GW:                                               # mixture over gap x temperature
                gv, gw = E.pick_group(groups, ser["id"])
                mus = np.concatenate([lg(E.mech_cold_components(prob, shared, gv, s_)) for s_ in sers])
                wts = np.concatenate([wT * gw for wT in W_GRID])
            else:
                mus, wts = comps, W_GRID
            sds = np.full(len(wts), sd_cold[name])
            crps = float(np.mean([E.crps_pit(z[j], mus[:, j], sds, wts)[0] for j in range(n)]))
            dense = np.array([cold_log(name, dict(s, t=tt)) for s in sers])
            dz = W_GRID @ dense
            pk = (E.peak_metrics(dict(ser, temp=ASSUMED_T), lambda u: np.exp(np.interp(u, tt, dz)) - C, tt)
                  if name != "Naive" else {"Peak-day error (t25 d)": np.nan, "Log peak ratio": np.nan})
            rows.append({"Series": ser["id"], "Cluster": ser["cluster"], "Task": "cold", "Model": name,
                         "Shape score": shape, "Absolute log-RMSE": absr, "CRPS (reported only)": crps,
                         "Peak-day error t25 d (reported only)": pk["Peak-day error (t25 d)"],
                         "Log peak ratio (reported only)": pk["Log peak ratio"], "Points scored": n})
            preds += [{"Series": ser["id"], "Task": "cold", "Model": name, "Index": j, "t": float(ser["t"][j]),
                       "Pred log(y+0.1)": float(zc[j])} for j in range(n)]
        if n >= 3:
            for name in WARM:
                zw = W_GRID @ np.array([warm_log(name, s) for s in sers])
                rows.append({"Series": ser["id"], "Cluster": ser["cluster"], "Task": "warm", "Model": name,
                             "Warm log-RMSE (points 3+)": float(np.sqrt(np.mean((z[2:] - zw[2:]) ** 2))),
                             "Points scored": n - 2})
                preds += [{"Series": ser["id"], "Task": "warm", "Model": name, "Index": j, "t": float(ser["t"][j]),
                           "Pred log(y+0.1)": float(zw[j])} for j in range(n)]
    out_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out_dir / f"series_scores{F.RUN_SUFFIX}.csv", index=False)
    pd.DataFrame(preds).to_csv(out_dir / f"predictions{F.RUN_SUFFIX}.csv", index=False)
    json.dump({"dev_set": F.DEV_SET_ID, "tag": tag, "lambda_template": lam_t, "lambda_meancurve": lam_m,
               "lolo_means_template": {str(k): v for k, v in means_t.items()},
               "lolo_means_meancurve": {str(k): v for k, v in means_m.items()},
               "cold_sd": sd_cold, "T_grid": T_GRID.tolist(), "W_grid": W_GRID.tolist()},
              open(out_dir / f"settings{F.RUN_SUFFIX}.json", "w"), indent=1)


# ------------------------------------------------------------------ development shape scores (protocol section 5)
def dev_shape_scores(sfx):
    from model.ailsa_craig import fit_ac as F
    C = F.C_LOG
    R = F.OUT
    src = [(f"lolo_qss_k15_lw{sfx}_points.csv", "Mechanistic v2", GW),
           (f"lolo_funcmean{sfx}_points.csv", "Mean curve, functional (flat ends)", "Mean curve, functional (flat ends)"),
           (f"lolo_meancurve{sfx}_points.csv", "Mean curve (h=2 d)", "Mean curve (h=2 d)"),
           (f"lolo_qss_k15_lw{sfx}_points.csv", "Template (shift+scale)", "Template (hand-set prior)"),
           (f"lolo_qss_k15_lw{sfx}_points.csv", "Naive", "Naive")]
    out = {}
    for f, model, name in src:
        d = pd.read_csv(R / f)
        d = d[d["Model"] == model].dropna(subset=["Cold pred"])
        per = []
        for (lab, sid), g in d.groupby(["Held-out lab", "Series"]):
            z, zc = np.log(g["y"].to_numpy() + C), np.log(np.clip(g["Cold pred"].to_numpy(), 0, None) + C)
            per.append((lab, float(np.sqrt(np.mean(((z - z.mean()) - (zc - zc.mean())) ** 2)))))
        out[name] = float(pd.DataFrame(per, columns=["lab", "s"]).groupby("lab")["s"].mean().mean())
    return out


# ------------------------------------------------------------------ aggregation and verdicts
def aggregate(out_dir, mode):
    lines, verdicts, clusters, dev_shape_all = [], [], [], []
    for set_id, sfx, label in SETS:
        sc = pd.read_csv(out_dir / f"series_scores{sfx}.csv")
        dss = dev_shape_scores(sfx)
        dev_shape_all.append({"Set": label, **dss})
        metric = {"cold": "Shape score", "warm": "Warm log-RMSE (points 3+)"}
        for task in ("cold", "warm"):
            d = sc[sc["Task"] == task]
            for cl, g in d.groupby("Cluster"):
                for m, gm in g.groupby("Model"):
                    v = gm[metric[task]]
                    clusters.append({"Set": label, "Task": task, "Cluster": cl, "Model": m,
                                     "Primary score": v.mean() if np.isfinite(v).all() else np.nan, "Series": len(gm)})
            if mode == "score":
                b = d[d["Series"] == "BAR12-F4B-AC"]
                for _, r in b.iterrows():
                    clusters.append({"Set": label, "Task": task, "Cluster": "BAR12 alone", "Model": r["Model"],
                                     "Primary score": r[metric[task]], "Series": 1})
        ct = pd.DataFrame([c for c in clusters if c["Set"] == label])
        main_cl = ["BTI network", "Huazhong"] if mode == "score" else sorted(
            c for c in ct["Cluster"].unique() if c.startswith("dev:"))
        for task, comp, dev_sign, role in COMPARISONS:
            row = {"Set": label, "Task": task, "Comparison": f"{GW} vs {comp}", "Role": role,
                   "Development direction (frozen rule)": "Gwanpua worse" if dev_sign > 0 else "Gwanpua better"}
            if task == "cold":
                ds = dss.get(GW, np.nan) - dss.get(comp, np.nan)
                row["Development shape-score diff (Gwanpua - comparator)"] = round(ds, 4)
                row["Development direction (shape score, reported beside)"] = (
                    "Gwanpua worse" if ds > 0 else "Gwanpua better" if ds < 0 else "tie or n/a")
            same, evaluable = 0, True
            for cl in main_cl:
                q = ct[(ct["Task"] == task) & (ct["Cluster"] == cl)].set_index("Model")["Primary score"]
                diff = float(q[GW] - q[comp]) if (GW in q and comp in q) else np.nan
                row[f"{cl}: diff (Gwanpua - comparator)"] = round(diff, 4) if np.isfinite(diff) else np.nan
                if not np.isfinite(diff):
                    evaluable = False
                    continue
                same += int(np.sign(diff) == dev_sign)
            if mode == "score":
                row["Result"] = ({2: "Consistent with development", 1: "Mixed", 0: "Not consistent"}[same]
                                 if evaluable else "Not evaluable")
            verdicts.append(row)
    pd.DataFrame(dev_shape_all).to_csv(out_dir / "development_shape_scores.csv", index=False)
    pd.DataFrame(clusters).to_csv(out_dir / "cluster_scores.csv", index=False)
    pd.DataFrame(verdicts).to_csv(out_dir / "verdicts.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(pd.DataFrame(verdicts).to_string(index=False))
    for ln in lines:
        print(ln)


def run(mode):
    out_dir = OUTROOT / ("dryrun_dev" if mode == "dry" else "scored")
    head, token = check_guards() if mode == "score" else ("dry run", "")
    for set_id, sfx, label in SETS:
        env = dict(os.environ, AC_DEV_SET=set_id, PYTHONDONTWRITEBYTECODE="1", **{TOKEN_ENV: token})
        r = subprocess.run([sys.executable, "-I", str(ROOT / SELF), "--worker", mode, str(out_dir)], env=env, cwd=ROOT)
        if r.returncode != 0:
            raise SystemExit(f"worker for {set_id} failed (rc={r.returncode}); the lock stays, do not re-run "
                             "without logging a deviation")
    aggregate(out_dir, mode)
    (out_dir / "run_info.json").write_text(json.dumps(
        {"mode": mode, "finished": datetime.now().isoformat(timespec="seconds"), "git_head": head,
         "protocol": PROTOCOL, "protocol_sha256": PROTOCOL_SHA, "freeze_commit": FREEZE_COMMIT,
         "python": sys.version, "numpy": np.__version__, "pandas": pd.__version__,
         "scipy": __import__("scipy").__version__}, indent=1))


if __name__ == "__main__":
    if "--worker" in sys.argv:
        i = sys.argv.index("--worker")
        worker(sys.argv[i + 1], Path(sys.argv[i + 2]))
    elif "--dry-run-dev" in sys.argv:
        run("dry")
    elif "--score-test-a" in sys.argv:
        run("score")
    else:
        raise SystemExit("usage: score_testA.py --dry-run-dev | --score-test-a")
