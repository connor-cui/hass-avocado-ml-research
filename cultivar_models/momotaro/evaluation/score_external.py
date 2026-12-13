"""Exploratory external check (frozen protocol sections 8-10 and 13; revision after the no-go). AI-written (Claude),
2026-12-13; revised the same day for the independent reviews docs/reviews/review_20261213_score_external.md (items
1-21) and review_20261213_score_external_second.md (items 1-16). Written from the frozen protocol and the arm's helpers
alone; no sealed value was opened while writing it (only the metadata in docs/momotaro_test_clusters.md: IDs,
temperatures, start stages).

Modes
  --write-hashes   Writes results/external/SCORER_HASHES.json: SHA-256 (CRLF normalised to LF) of this script, the
                   frozen protocol, the helper modules, the parent modules they import, the development CSVs and the
                   two Phase 6 files that decide the model (primary_fit.json, e1e2_decision.json).
  --dry-run-dev    CODE CHECK ONLY; never reads sealed data. prepare() and the self-test on development stand-ins
                   (A3-F2-20C re-timed to the turning start, 20 C, for GIF; A3-F2-25C from mature green, 25 C, for
                   MIE), in-sample, with the hashes, the library versions and any imported module file that is not
                   hashed recorded. Output: results/external/dryrun_dev.json.
  --score          SCORING (once). It refuses if results/external/SCORED.lock, the loader's SCORING_LOCK.json or
                   SCORING_LOCK.used.json exists, then checks the section 10 preconditions: date <= 2027-01-31; the
                   frozen protocol's recorded hash; every hashed file equal to SCORER_HASHES.json and to the hashes the
                   dry run recorded; every imported module file under the repository hashed; hashed files,
                   SCORER_HASHES.json and dryrun_dev.json committed and clean; HEAD pushed; none of the three lock
                   files in the git history. Then prepare() builds every development-side object (E1/E2 decision,
                   checked against Phase 6's E1 criteria and D1-D3 checks, and the chosen fit; SITAR fits df 5, 4
                   and 6; naive level; t_br and t_start per target; model state at every t_start), the self-test runs
                   and must reproduce the dry run's numbers (rtol 1e-6), both output folders must be writable, and the
                   two sealed final CSVs must exist (existence only). Only then are SCORED.lock (timestamp, git HEAD,
                   hashes, versions) and the loader's SCORING_LOCK.json written. After the lock, per target and GIF
                   first: sealed-file SHA-256 against the recorded final hash, load (values parsed from the hashed
                   bytes must equal the loader's), validate, score, print the row, write the outputs atomically. An
                   error in one target or one write is stored and the next target is still scored. Finally
                   SCORING_LOCK.json is renamed SCORING_LOCK.used.json (deleted if the rename fails), which closes the
                   loader. Nothing is retried.
                   Outputs: results/external/scored.json (scores, classes, t_start, provenance, hashes, git HEAD,
                   versions, timestamp); observed values and predictions go to ARRAYS, outside the repository.
                   If the run is killed (power loss) after SCORED.lock exists: rename SCORING_LOCK.json to
                   SCORING_LOCK.used.json by hand, commit and push SCORED.lock, the used lock and whatever scored.json
                   holds, and log it. Never rerun.

What is scored (sections 8-9): primary = cold-start shape score (centred log(y + 0.1) RMSE), model minus the SITAR-type
comparator (df 5), classed against a margin of 10 % of the comparator's score (better / worse / no clear difference;
"not computable" when a score is not finite); secondary = warm score (first 2 points fitted, log RMSE on the rest),
margin 10 % of the warm comparator's score. Also reported without a class: naive cold (constant) and naive warm (mean
log of the first 2 points). The model is the Phase 6 fit named by results/phase6/e1e2_decision.json (primary under E1;
the Ea = 59 refit or the calibration fallback under E2); this script never fits it. The comparator uses that fit's
Ea_clim. No test, no interval, no decision rule. Wording (section 13): "check", never "test"; GIF is "1 exploratory
external lab (not counted as G)", MIE "excluded by X3, shown for completeness".

Sensitivities on the external check (declared before hashing, deviations log 12-13): turning anchor +0 / +2 d (GIF);
SITAR df 4 and 6 (t_br from each curve, used by model and comparator); per-series A3 f0 (the Phase 6 per-series-f0 fit
with the chosen model's fixed terms, loaded, never refitted). A sensitivity whose fit did not converge is classed "not
computable" (d and margin kept). Not computed: registered (peak-aligned) mean curve. Not applied: the other section 11
families. Not applicable: fruit mass (no nominal mass was used).

Implementation choices where the protocol is not explicit (fixed here, before scoring):
  1. The naive cold level is the section-4-weighted mean of log(y + 0.1) over all development points. Centring removes
     any constant, so the naive cold score is the centred RMS of the observed log values whatever the level.
  2. Per-lab score = the single series' score (one series per external cluster).
  3. MIE starts at mature green (t_start = 0) at 25 C; GIF at turning (t_br(20 C) + 1 d) at 20 C.
  4. Under the per-series f0 sensitivity, the comparator and t_start stay those of the chosen fit; the per-series fit
     has the chosen fit's fixed Ea_clim (and theta under the fallback).
  5. Sealed files are hashed raw, as recorded in docs/momotaro_protocol_hashes.md; scorer files with CRLF -> LF.
  6. sd_dig is used only by the warm block; a non-positive or non-finite sd_dig makes the warm block "not computable".
"""
import sys, os, io, json, hashlib, argparse, subprocess, tempfile, traceback, datetime, dataclasses
from pathlib import Path
ARM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ARM))
import momotaro
import numpy as np
import pandas as pd
import scipy
from momotaro import fit as FT, data as D, score as SC, sitar as SI, model as M
from model.ailsa_craig.baseline_aligned import shape

if ARM != momotaro.ARM:
    raise SystemExit(f"momotaro was imported from {momotaro.ARM}, not from this checkout {ARM}")

ROOT = momotaro.ROOT
ARM_REL = ARM.relative_to(ROOT).as_posix()
EXT = ARM / "results" / "external"
P6 = ARM / "results" / "phase6"
ARRAYS = Path(r"D:\Connor's_Drive\Codex_Editing_downloads\momotaro\external\scored_arrays.json")
REAL_SEALED, REAL_EXT = D.SEALED, EXT
CUTOFF = datetime.date(2027, 1, 31)
PROTOCOL = "docs/momotaro_protocol_FROZEN_20261210.md"
PROTOCOL_SHA256 = "76180f41e5736b1fda269c825250fe3e1754ff89209f90f60a5475a279060759"
SEALED_SHA256 = {"GIF06-F2-CTRL": "a7895696821ebf060c31158bb8379e72e30ca2fd5f335f52b66764b361903872",
                 "MIE01-F5B-NA25": "305d85410ada561c6091916b895f202d3072af0544a943b5669eb66e50ec79d3"}
HASHED = ([f"{ARM_REL}/{p}" for p in ("evaluation/score_external.py", PROTOCOL, "momotaro/__init__.py",
                                      "momotaro/score.py", "momotaro/sitar.py", "momotaro/model.py",
                                      "momotaro/fit.py", "momotaro/data.py")]
          + ["model/__init__.py"]
          + [f"model/ailsa_craig/{m}.py" for m in ("__init__", "baseline_aligned", "baseline_sitar", "simulate_ac",
                                                   "fit_ac", "evaluate_ac", "baseline_meancurve")]
          + [f"{ARM_REL}/data/development/final/{sid}.csv" for sid in D.DEV_META])
PHASE6_FILES = ("primary_fit.json", "e1e2_decision.json")
NORMALISATION = "SHA-256 of the file bytes with CRLF replaced by LF; sealed files are hashed raw"

LABEL = "Exploratory, after a failed go/no-go (logged deviation): external check"
TARGETS = {"GIF06-F2-CTRL": {"temp_c": 20.0, "start": "turning",
                             "role": "1 exploratory external lab (not counted as G)"},
           "MIE01-F5B-NA25": {"temp_c": 25.0, "start": "mature_green",
                              "role": "excluded by X3, shown for completeness"}}
STAND_INS = {"GIF06-F2-CTRL": "A3-F2-20C", "MIE01-F5B-NA25": "A3-F2-25C"}
MODEL_KEYS = {"E1": ("primary",), "E2": ("e2_refit", "fallback")}
PER_SERIES_KEYS = {"primary": "per_series_f0", "e2_refit": "per_series_f0_e2_refit",
                   "fallback": "per_series_f0_fallback"}
E1_CRITERIA = ("criterion_1_interval_inside_and_contains_mode", "criterion_2_laplace_sd_le_10",
               "criterion_3_not_at_bound", "criterion_4_recovery")
OFFSETS = (0.0, 2.0)
UNCONVERGED = "sensitivity fit did not converge"
SENSITIVITIES = {
    "turning_offset_0, turning_offset_2": "turning anchor t_br + 0 d and + 2 d (sections 8, 11); GIF only",
    "sitar_df4, sitar_df6": "SITAR-type comparator df 4 and 6 (sections 8, 9, 11); t_br from the same curve, used by "
                            "model and comparator",
    "per_series_f0": "per-series A3 f0 (sections 8, 11): weighted mean logit f0 of the A3 series from the Phase 6 "
                     "per-series-f0 fit with the chosen model's fixed terms (loaded, never refitted); comparator and "
                     "t_start as the chosen fit",
    "warm naive": "mean of log(y + 0.1) over the first 2 points, scored on points 3 onward (section 9)",
    "unconverged fits": "a sensitivity whose fit did not converge is classed 'not computable' (d and margin kept)"}
NOT_APPLIED = {
    "registered (peak-aligned) mean curve": "not computed: Momotaro adaptation unspecified in the frozen protocol",
    "fruit mass 150 / 250 g": "not applicable: no nominal fruit mass used (deviations log 12-10)",
    "other section 11 families (Ea_clim prior SD 40 and flat; Ea_diff 10 / 30; digitisation 0 / 1 / 2 x sd_dig; "
    "kdiff 10 / 25; parent source; Student-t; cumulative AR(1); quality weights 1; cultivar sets; flags F1-F5 "
    "dropped; A1 dropped)": "not applied to the external check (development-only sensitivities; declared before "
                            "hashing)"}


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest()


def hashed_paths():
    out = {k: ROOT / k for k in HASHED}
    out.update({f"{ARM_REL}/results/phase6/{f}": P6 / f for f in PHASE6_FILES})
    return out


def current_hashes():
    return {k: sha(p) for k, p in hashed_paths().items()}


def unhashed_modules():
    """Imported module files under the repository that are not in HASHED (review 2, item 6)."""
    out = set()
    for mod in list(sys.modules.values()):
        f = getattr(mod, "__file__", None)
        if not f:
            continue
        p = Path(os.path.abspath(f))
        try:
            key = p.relative_to(ROOT).as_posix()
        except ValueError:
            continue
        if key not in HASHED:
            out.add(key)
    return sorted(out)


def versions():
    return {"python": sys.version, "numpy": np.__version__, "scipy": scipy.__version__, "pandas": pd.__version__}


def jsonable(v):
    if isinstance(v, dict): return {str(k): jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [jsonable(x) for x in v]
    if isinstance(v, np.ndarray): return jsonable(v.tolist())
    if isinstance(v, (np.bool_, np.integer)): return v.item()
    if isinstance(v, (float, np.floating)): return float(v) if np.isfinite(v) else None
    return v


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(jsonable(obj), fh, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def git_head():
    try:
        return git("rev-parse", "HEAD")
    except SystemExit:
        return None


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def rel(path):
    return Path(os.path.relpath(path, ROOT)).as_posix()


def same_path(a, b):
    return os.path.normcase(os.path.abspath(str(a))) == os.path.normcase(os.path.abspath(str(b)))


def lock_files():
    loader = Path(D.LOCK)
    return EXT / "SCORED.lock", loader, loader.with_name("SCORING_LOCK.used.json")


def preconditions():
    """Section 10 and review items 5-6 (second review items 6, 7); any failure stops before the lock."""
    if datetime.date.today() > CUTOFF:
        raise SystemExit(f"after the scoring cutoff {CUTOFF}")
    if sha(ARM / PROTOCOL) != PROTOCOL_SHA256:
        raise SystemExit("the frozen protocol does not match its recorded hash")
    rec_path, dry_path = EXT / "SCORER_HASHES.json", EXT / "dryrun_dev.json"
    for p in (rec_path, dry_path):
        if not p.exists():
            raise SystemExit(f"{p} does not exist")
    rec, cur = read_json(rec_path)["files"], current_hashes()
    bad = sorted(k for k in set(rec) | set(cur) if rec.get(k) != cur.get(k))
    if bad:
        raise SystemExit(f"hash mismatch, refusing to score: {bad}")
    if read_json(dry_path).get("hashes") != cur:
        raise SystemExit("the development dry run did not record the current hashes")
    loose = unhashed_modules()
    if loose:
        raise SystemExit(f"imported module files not covered by the hashes: {loose}")
    files = [rel(p) for p in (*hashed_paths().values(), rec_path, dry_path)]
    git("ls-files", "--error-unmatch", "--", *files)
    dirty = git("status", "--porcelain", "--", *files)
    if dirty:
        raise SystemExit(f"hashed files not committed or not clean:\n{dirty}")
    if not git("branch", "-r", "--contains", "HEAD"):
        raise SystemExit("HEAD is not pushed (no remote branch contains it)")
    for p in lock_files():
        if git("log", "--all", "--format=%H", "--", rel(p)):
            raise SystemExit(f"{p.name} is in the git history: the check was already scored")


def spec_for(key, per_series_f0=False):
    base = {"primary": {}, "e2_refit": {"ea_fixed": 59.0},
            "fallback": {"ea_fixed": 59.0, "theta_fixed": M.AC["theta25"]}}[key]
    return FT.Spec(per_series_f0=per_series_f0, **base)


def fixed_terms_match(params, spec):
    ok = spec.ea_fixed is None or abs(params["ea"] - spec.ea_fixed) <= 1e-9
    return ok and (spec.theta_fixed is None or abs(params["log_theta"] - np.log(spec.theta_fixed)) <= 1e-9)


def interval_checks(at_bound, profiles, names):
    """D1-D3 as in phase6_primary.py: no free parameter at a bound, profile limits strictly inside the bounds."""
    finite = {}
    for n in names:
        pr, (lo_b, hi_b) = profiles[n], FT.bounds_for(n)
        finite[n] = bool(lo_b < pr["lo"] and pr["hi"] < hi_b and not pr["cut_lo"] and not pr["cut_hi"])
    return {"no_free_parameter_at_bound": not any(at_bound.values()), "finite_profile_interval": finite}


def passes(checks):
    return bool(checks) and checks["no_free_parameter_at_bound"] is True and \
        all(v is True for v in checks["finite_profile_interval"].values())


def primary_checks(pf):
    names = ("log_theta", "log_kclim")
    if not all(f"profile_{n}" in pf for n in names):
        return None
    return interval_checks(pf["primary"]["at_bound"], {n: pf[f"profile_{n}"] for n in names}, names)


def decision_checks(key, pf):
    """The decision must agree with Phase 6's E1 criteria and D1-D3 checks (second review item 4)."""
    if "e1" not in pf:
        raise SystemExit("primary_fit.json has no E1 criteria ('e1')")
    crit = {k: pf["e1"].get(k) for k in E1_CRITERIA}
    e1_pass = all(v is True for v in crit.values())
    out = {"e1_criteria": crit, "primary_checks": primary_checks(pf) if e1_pass else "not needed (E1 criteria fail)"}
    if key == "primary":
        if not e1_pass:
            raise SystemExit(f"E1 named, but the E1 criteria are not all passed: {crit}")
        if not passes(out["primary_checks"]):
            raise SystemExit(f"E1 named, but the primary fit fails D1-D3: {out['primary_checks']}")
        return out
    if e1_pass and passes(out["primary_checks"]):
        raise SystemExit("E2 named, but the E1 criteria and the primary fit's D1-D3 checks all pass")
    out["e2_refit_checks"] = pf.get("e2_refit", {}).get("checks")
    if key == "e2_refit" and not passes(out["e2_refit_checks"]):
        raise SystemExit(f"e2_refit named, but it fails D1-D3: {out['e2_refit_checks']}")
    if key == "fallback":
        if out["e2_refit_checks"] is None or passes(out["e2_refit_checks"]):
            raise SystemExit("fallback named, but the E2 refit's D1-D3 checks are missing or pass")
        out["fallback_checks"] = pf["fallback"].get("checks")
        if not passes(out["fallback_checks"]):
            raise SystemExit(f"fallback named, but it fails its own checks: {out['fallback_checks']}")
    return out


def load_decision():
    """E1/E2 decision and the Phase 6 fits it names (review item 2; second review items 1, 4)."""
    for f in ("GATE_OPEN.json", *PHASE6_FILES):
        if not (P6 / f).exists():
            raise SystemExit(f"{P6 / f} does not exist")
    dec, pf = read_json(P6 / "e1e2_decision.json"), read_json(P6 / "primary_fit.json")
    outcome, key = dec.get("outcome"), dec.get("model_key")
    if outcome not in MODEL_KEYS or key not in MODEL_KEYS[outcome]:
        raise SystemExit(f"unknown E1/E2 outcome or model key: {outcome!r}, {key!r}")
    if not dec.get("reason"):
        raise SystemExit("the E1/E2 decision gives no reason")
    psf_key = PER_SERIES_KEYS[key]
    for k in (key, psf_key):
        if k not in pf:
            raise SystemExit(f"primary_fit.json has no {k!r} entry")
    entry, spec, psf = pf[key], spec_for(key), pf[psf_key]
    if entry.get("success") is not True:
        raise SystemExit(f"Phase 6 fit {key!r} did not succeed")
    if not fixed_terms_match(entry["params"], spec):
        raise SystemExit(f"{key!r} does not have its fixed terms (Ea {entry['params']['ea']}, expected "
                         f"{spec.ea_fixed}; theta fixed {spec.theta_fixed})")
    if not fixed_terms_match(psf["params"], spec):
        raise SystemExit(f"{psf_key!r} does not have the fixed terms of {key!r} (Ea {psf['params']['ea']})")
    checks = decision_checks(key, pf)
    return dec, key, spec, entry, psf_key, psf, checks


def naive_level(series):
    w = np.concatenate([s["v"] * s["w"] for s in series]); z = np.concatenate([np.log(s["y"] + D.C_LOG) for s in series])
    return float(np.sum(w * z) / np.sum(w))


def sitar_diagnostics(sfit):
    return {k: sfit[k] for k in ("df", "ea_kj", "success", "starts_agree", "max_grad", "at_bound", "nll", "s", "b_bar")}


def variant(ctx, model, df, meta, offset=SC.TURNING_OFFSET):
    sfit = ctx["sitar"][df]
    t_br = SI.t_breaker(sfit, meta["temp_c"]) if meta["start"] == "turning" else None
    t0 = SC.t_start_for(meta["start"], sfit, meta["temp_c"], offset)
    state = None
    if np.isfinite(t0):
        res, spec = ctx["models"][model]
        _, f, c = SC.model_cold(res, spec, np.zeros(1), meta["temp_c"], t0)
        state = (f, c)
    return {"model": model, "sitar_df": df, "turning_offset": offset if meta["start"] == "turning" else None,
            "t_br": t_br, "t_start": t0, "state": state,
            "fit_success": bool(ctx["model_success"][model] and sfit["success"])}


def prepare():
    """Every development-side object, before the lock (review item 1)."""
    dec, key, spec, entry, psf_key, psf, checks = load_decision()
    series = D.load_development()
    res = {"params": entry["params"], "weights": {s["id"]: s["v"] for s in series}}
    ea = float(res["params"]["ea"])
    sitar = {df: SI.fit_sitar(series, ea, df=df) for df in (SI.PRIMARY_DF, *SI.SENS_DF)}
    t_br20 = SI.t_breaker(sitar[SI.PRIMARY_DF], 20.0)
    if not sitar[SI.PRIMARY_DF]["success"] or not np.isfinite(t_br20):
        raise SystemExit(f"SITAR df {SI.PRIMARY_DF} fit unusable: success {sitar[SI.PRIMARY_DF]['success']}, "
                         f"t_br(20 C) {t_br20}")
    ctx = {"decision": dec, "model_key": key, "spec": spec, "series": series, "ea": ea, "sitar": sitar,
           "level": naive_level(series), "t_br20": t_br20, "decision_checks": checks,
           "fit": {k: entry.get(k) for k in ("success", "at_bound", "objective", "checks")},
           "per_series_f0_fit": {"key": psf_key, **{k: psf.get(k) for k in ("success", "at_bound", "objective")}},
           "models": {"chosen": (res, spec),
                      "per_series_f0": ({"params": psf["params"], "weights": psf["weights"]},
                                        spec_for(key, per_series_f0=True))},
           "model_success": {"chosen": True, "per_series_f0": psf.get("success") is True},
           "variants": {}}
    for sid, meta in TARGETS.items():
        va = {"primary": variant(ctx, "chosen", SI.PRIMARY_DF, meta)}
        if meta["start"] == "turning":
            va.update({f"turning_offset_{o:g}": variant(ctx, "chosen", SI.PRIMARY_DF, meta, o) for o in OFFSETS})
        va.update({f"sitar_df{df}": variant(ctx, "chosen", df, meta) for df in SI.SENS_DF})
        va["per_series_f0"] = variant(ctx, "per_series_f0", SI.PRIMARY_DF, meta)
        ctx["variants"][sid] = va
    return ctx


def provenance(ctx):
    return {"e1e2": ctx["decision"], "model_key": ctx["model_key"], "spec": dataclasses.asdict(ctx["spec"]),
            "decision_checks": ctx["decision_checks"], "fit": ctx["fit"], "ea_used": ctx["ea"],
            "naive_level": ctx["level"], "t_br_20C": ctx["t_br20"],
            "sitar": {str(df): sitar_diagnostics(s) for df, s in ctx["sitar"].items()},
            "per_series_f0_fit": ctx["per_series_f0_fit"], "sensitivities": SENSITIVITIES,
            "not_applied": NOT_APPLIED, "versions": versions()}


def verdict(d, margin):
    out = {"d": d, "margin": margin}
    if np.isfinite(d) and np.isfinite(margin):
        out["class"] = SC.classify(d, margin)
    else:
        out.update({"class": "not computable", "reason": "a score is not finite"})
    return out


def cold_block(y, ym, ys):
    sm, ss = shape(y, ym), shape(y, ys)
    return {"shape_model": sm, "shape_sitar": ss, **verdict(sm - ss, 0.10 * ss)}


def cold_model(ctx, v, t, temp_c):
    res, spec = ctx["models"][v["model"]]
    p = res["params"]
    f, c = v["state"]
    return M.efflux_from_state(t, f, c, np.exp(p["log_theta"]), np.exp(p["log_kclim"]), 1000.0 * p["ea"], temp_c,
                               kdiff25=spec.kdiff25)


def sensitivity_block(ctx, v, t, y, temp_c):
    out = {k: v[k] for k in ("model", "sitar_df", "turning_offset", "t_br", "t_start", "fit_success")}
    if v["state"] is None:
        return {**out, "class": "not computable", "reason": "t_start not finite (the SITAR curve has no rise)"}
    ys = SI.predict_cold(ctx["sitar"][v["sitar_df"]], t, temp_c, v["t_start"])
    out.update({"f_at_start": v["state"][0], **cold_block(y, cold_model(ctx, v, t, temp_c), ys)})
    if not v["fit_success"]:
        out.update({"class": "not computable", "reason": UNCONVERGED})
    return out


def warm_block(ctx, v, ext, temp_c):
    if ext["t"].size <= 2:
        return {"class": "not computed", "reason": "fewer than 3 points"}, {}
    if not np.all(np.isfinite(ext["sd_dig"]) & (ext["sd_dig"] > 0)):
        return {"class": "not computable", "reason": "sd_dig not finite and positive at every point"}, {}
    res, spec = ctx["models"][v["model"]]
    wm, ym, um = SC.model_warm(res, spec, ext, temp_c, v["t_start"])
    ws, ys, us = SC.sitar_warm(ctx["sitar"][v["sitar_df"]], ext, temp_c, v["t_start"])
    level = float(np.mean(ext["z"][:2]))
    wn = SC.logrmse(ext["y"][2:], np.full(ext["y"].size - 2, np.exp(level) - D.C_LOG))
    return ({"model": wm, "sitar": ws, "naive": wn, **verdict(wm - ws, 0.10 * ws)},
            {"warm_model": ym, "warm_sitar": ys, "warm_naive_level": level, "warm_params_model": um,
             "warm_params_sitar": us})


def score_target(ctx, ext, sid):
    """Scores one (validated) series as target sid. Returns (row for scored.json, arrays for ARRAYS)."""
    meta = TARGETS[sid]
    temp, t, y = meta["temp_c"], ext["t"], ext["y"]
    pv = ctx["variants"][sid]["primary"]
    ym = cold_model(ctx, pv, t, temp)
    ys = SI.predict_cold(ctx["sitar"][pv["sitar_df"]], t, temp, pv["t_start"])
    yn = np.full(t.size, np.exp(ctx["level"]) - D.C_LOG)
    row = {"role": meta["role"], "temp_c": temp, "start": meta["start"], "n_points": int(t.size),
           "model_key": ctx["model_key"], "t_br": pv["t_br"], "t_start": pv["t_start"], "f_at_start": pv["state"][0],
           "cold": cold_block(y, ym, ys), "cold_shape_naive": shape(y, yn)}
    arrays = {"t": t, "y": y, "sd_dig": ext["sd_dig"], "cold_model": ym, "cold_sitar": ys, "cold_naive": yn}
    try:
        row["warm"], warm_arrays = warm_block(ctx, pv, ext, temp)
        arrays.update(warm_arrays)
    except Exception:
        row["warm"] = {"error": traceback.format_exc()}
    row["sensitivities"] = {}
    for name, v in ctx["variants"][sid].items():
        if name == "primary":
            continue
        try:
            row["sensitivities"][name] = sensitivity_block(ctx, v, t, y, temp)
        except Exception:
            row["sensitivities"][name] = {"error": traceback.format_exc()}
    return row, arrays


def validate(ext, sid, ids):
    """Review item 8: drop non-finite rows, clip t at 0 as for development, check the ID, n >= 3 and y > -0.1.
    sd_dig is checked by the warm block, the only place it is used."""
    if set(ids) != {sid}:
        raise ValueError(f"series_id column {sorted(set(ids))} does not match {sid}")
    t, y, sd = (np.asarray(ext[k], float) for k in ("t", "y", "sd_dig"))
    keep = np.isfinite(t) & np.isfinite(y)
    clipped = int(np.sum(t[keep] < 0))
    t, y, sd = np.clip(t[keep], 0.0, None), y[keep], sd[keep]
    if t.size < 3:
        raise ValueError(f"{sid}: {t.size} usable points (< 3)")
    if np.any(y <= -D.C_LOG):
        raise ValueError(f"{sid}: {int(np.sum(y <= -D.C_LOG))} value(s) at or below -0.1, log(y + 0.1) undefined")
    cleaning = {"rows": int(keep.size), "dropped_non_finite": int(keep.size - keep.sum()), "t_clipped_to_0": clipped,
                "sd_dig_finite_positive": bool(np.all(np.isfinite(sd) & (sd > 0)))}
    return {"id": sid, "t": t, "y": y, "z": np.log(y + D.C_LOG), "sd_dig": sd}, cleaning


def load_sealed(sid):
    """Hash check, then the gated loader; the values scored must be those of the hashed bytes."""
    path = D.SEALED / f"{sid}.csv"
    with open(path, "rb") as fh:
        raw = fh.read()
    got = hashlib.sha256(raw).hexdigest()
    if got != SEALED_SHA256[sid]:
        raise RuntimeError(f"{sid}: sealed file SHA-256 {got} is not the recorded final hash {SEALED_SHA256[sid]}")
    ext = D.load_external(sid)
    df = pd.read_csv(io.BytesIO(raw)).sort_values("t_d")
    for col, k in (("t_d", "t"), ("y_uL_kg_h", "y"), ("sd_dig_log", "sd_dig")):
        if not np.array_equal(df[col].to_numpy(float), ext[k], equal_nan=True):
            raise RuntimeError(f"{sid}: {col} from the loader differs from the hashed bytes")
    return validate(ext, sid, df["series_id"].astype(str).tolist())


def stand_in(ctx, sid):
    """Development stand-in for target sid, re-timed so that its t_start is day 0 (review items 3, 13)."""
    dev = next(s for s in ctx["series"] if s["id"] == STAND_INS[sid])
    t0 = ctx["variants"][sid]["primary"]["t_start"]
    keep = dev["t"] >= t0
    ext = {"t": dev["t"][keep] - t0, "y": dev["y"][keep], "sd_dig": dev["sd_dig"][keep]}
    return validate(ext, sid, [sid] * int(keep.sum()))


def problems(obj, path=""):
    if isinstance(obj, dict):
        if "error" in obj:
            yield f"{path}: error"
        if obj.get("class") in ("not computable", "not computed") and obj.get("reason") != UNCONVERGED:
            yield f"{path}: {obj['class']}"
        for k, v in obj.items():
            yield from problems(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple, np.ndarray)):
        for i, v in enumerate(obj):
            yield from problems(v, f"{path}[{i}]")
    elif isinstance(obj, (float, np.floating)) and not np.isfinite(obj):
        yield f"{path}: not finite"


def differences(a, b, path="", rtol=1e-6):
    """Paths where two JSON-like trees differ (numbers compared with rtol)."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                yield f"{path}.{k}: missing"
            else:
                yield from differences(a[k], b[k], f"{path}.{k}", rtol)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            yield f"{path}: length {len(a)} vs {len(b)}"
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                yield from differences(x, y, f"{path}[{i}]", rtol)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) \
            and not isinstance(b, bool):
        if not np.isclose(a, b, rtol=rtol, atol=0.0):
            yield f"{path}: {a} vs {b}"
    elif a != b:
        yield f"{path}: {a!r} vs {b!r}"


def self_test(ctx):
    """The exact score_target() on the development stand-ins; every number must be finite (review item 3)."""
    rows = {}
    for sid, meta in TARGETS.items():
        ext, cleaning = stand_in(ctx, sid)
        row, arrays = score_target(ctx, ext, sid)
        bad = list(problems(row)) + list(problems(arrays))
        pv = ctx["variants"][sid]["primary"]
        if not 0 < row["f_at_start"] < 1:
            bad.append(f"f_at_start {row['f_at_start']}")
        res, spec = ctx["models"]["chosen"]
        ref = SC.model_cold(res, spec, ext["t"], meta["temp_c"], pv["t_start"])[0]
        if not np.allclose(arrays["cold_model"], ref, rtol=1e-9, atol=0.0):
            bad.append("cold prediction from the stored state differs from score.model_cold")
        if bad:
            raise SystemExit(f"self-test failed on the stand-in for {sid}, refusing before the lock: {bad}")
        rows[sid] = {"stand_in": STAND_INS[sid], "cleaning": cleaning, **row}
    return rows


def probe_writable(*folders):
    for d in folders:
        Path(d).mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=d) as fh:
            fh.write(b"probe")


def write_hashes():
    if (EXT / "SCORED.lock").exists():
        raise SystemExit("already scored: the hashes are not rewritten")
    missing = [k for k, p in hashed_paths().items() if not p.exists()]
    if missing:
        raise SystemExit(f"cannot hash, missing: {missing}")
    if sha(ARM / PROTOCOL) != PROTOCOL_SHA256:
        raise SystemExit("the frozen protocol does not match its recorded hash")
    write_json(EXT / "SCORER_HASHES.json", {"normalisation": NORMALISATION, "written": now(), "git_head": git_head(),
                                            "files": current_hashes()})
    print(f"wrote {EXT / 'SCORER_HASHES.json'}")


def dry_run():
    ctx = prepare()
    rows = self_test(ctx)
    hashes, rec = current_hashes(), EXT / "SCORER_HASHES.json"
    out = {"label": "DRY RUN on development stand-ins (in-sample); not a result", "timestamp": now(),
           "git_head": git_head(), "normalisation": NORMALISATION, "hashes": hashes,
           "matches_SCORER_HASHES": read_json(rec)["files"] == hashes if rec.exists() else None,
           "unhashed_modules": unhashed_modules(), **provenance(ctx), "scores": rows}
    write_json(EXT / "dryrun_dev.json", out)
    print(json.dumps(jsonable(out), indent=1))


def score(check_repo=True):
    """The single scoring run. check_repo=False exists only for tests/test_score_external.py and refuses the real
    sealed and output folders."""
    if not check_repo and (same_path(D.SEALED, REAL_SEALED) or same_path(EXT, REAL_EXT)):
        raise SystemExit("check_repo=False is for temporary test folders only")
    lock, loader_lock, used_lock = lock_files()
    for p in (lock, loader_lock, used_lock):
        if p.exists():
            raise SystemExit(f"refusing: {p} exists (already scored, or a killed run; see the docstring)")
    if check_repo:
        preconditions()
    hashes = current_hashes()
    ctx = prepare()
    rows = self_test(ctx)
    dry_path = EXT / "dryrun_dev.json"
    if dry_path.exists():
        diff = list(differences(jsonable(rows), read_json(dry_path)["scores"]))
        if diff:
            raise SystemExit(f"self-test does not reproduce the dry run, refusing before the lock: {diff[:10]}")
    probe_writable(EXT, ARRAYS.parent)
    missing = [sid for sid in TARGETS if not os.path.exists(D.SEALED / f"{sid}.csv")]
    if missing:
        raise SystemExit(f"sealed final files missing: {missing}")

    stamp, head = now(), git_head()
    out = {"label": LABEL, "timestamp": stamp, "git_head": head, "normalisation": NORMALISATION, "hashes": hashes,
           "sealed_sha256": SEALED_SHA256, "arrays_file": str(ARRAYS), **provenance(ctx), "scores": {},
           "write_errors": []}
    arrays = {"label": f"{LABEL}: observed values and predictions (kept outside the repository)",
              "timestamp": stamp, "git_head": head, "series": {}}
    record = json.dumps({"scored": stamp, "git_head": head, "normalisation": NORMALISATION, "hashes": hashes,
                         "versions": versions()}, indent=1)
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(record)
        fh.flush()
        os.fsync(fh.fileno())
    try:
        write_json(loader_lock, {"series": list(TARGETS), "created": stamp})
        for sid, meta in TARGETS.items():
            try:
                ext, cleaning = load_sealed(sid)
                row, arrays["series"][sid] = score_target(ctx, ext, sid)
                row["cleaning"] = cleaning
            except Exception:
                row = {"role": meta["role"], "temp_c": meta["temp_c"], "start": meta["start"],
                       "error": traceback.format_exc()}
            out["scores"][sid] = row
            print(json.dumps(jsonable({sid: row})), flush=True)
            for path, obj in ((EXT / "scored.json", out), (ARRAYS, arrays)):
                try:
                    write_json(path, obj)
                except Exception:
                    out["write_errors"].append({"after": sid, "file": str(path), "error": traceback.format_exc()})
    finally:
        if loader_lock.exists():
            try:
                os.replace(loader_lock, used_lock)
            except OSError:
                loader_lock.unlink()
                print(f"{loader_lock} could not be renamed and was deleted; the loader is closed", flush=True)
    print(json.dumps(jsonable(out), indent=1))
    print("Commit and push results/external/SCORED.lock, SCORING_LOCK.used.json and scored.json now.")
    return out


def main():
    ap = argparse.ArgumentParser(description="Exploratory external check (see the module docstring).")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write-hashes", action="store_true")
    g.add_argument("--dry-run-dev", action="store_true")
    g.add_argument("--score", action="store_true")
    a = ap.parse_args()
    if a.write_hashes:
        write_hashes()
    elif a.dry_run_dev:
        dry_run()
    else:
        score()


if __name__ == "__main__":
    main()
