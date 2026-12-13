"""Exploratory external check (frozen protocol sections 8-10, revision after the no-go). AI-written (Claude),
2026-12-13. Written from the frozen protocol and the arm's frozen helpers alone; no sealed value was opened while
writing it (only the metadata in docs/momotaro_test_clusters.md: IDs, temperatures, start stages).

Modes
  --dry-run-dev      CODE CHECK ONLY: the same pipeline with development series A3-F2-20C (as if GIF, turning start,
                     20 C) and A3-F2-25C (as if MIE, mature-green start, 25 C), in-sample. Never reads sealed data.
                     Output: results/external/dryrun_dev.json. Not a result.
  --score            SCORING (once). Before any sealed value is read it checks that: the gate record exists; the
                     E1/E2 decision file results/phase6/e1e2_decision.json exists; this script, the frozen protocol
                     and the helper modules match the SHA-256 recorded in results/external/SCORER_HASHES.json; and
                     results/external/SCORED.lock does not exist. It then creates SCORED.lock (exclusive) and the
                     loader's SCORING_LOCK.json, and scores GIF (counted descriptively) and MIE (excluded by X3,
                     shown only). Output: results/external/scored.json.

What is scored (protocol): primary = cold-start shape score (centred log(y + 0.1) RMSE), model minus SITAR-type
comparator, classified against a margin of 10 % of the comparator's score (better / worse / no clear difference);
secondary = warm score (first 2 points fitted, log RMSE on the rest), margin 10 % of the warm comparator's score;
also reported without a class: the naive cold prediction (weighted development mean of log(y + 0.1), constant).
Sensitivities for the turning anchor: +0 d and +2 d (GIF only). No test, no interval, no decision rule.
The primary development fit is the Phase 6 fit under E1; under E2 it is refitted here with Ea_clim fixed at
59 kJ/mol (all else free), as section 7 requires. The comparator uses the primary fit's Ea_clim.

Implementation choices where the protocol is not explicit (fixed here, before scoring):
  1. The naive comparator is the section-4-weighted mean of log(y + 0.1) over all development points.
  2. Per-lab score = the single series' score (one series per external cluster).
  3. MIE starts at mature green (t_start = 0) at 25 C; GIF at turning (t_br(20 C) + 1 d) at 20 C.
"""
import sys, os, json, hashlib, argparse
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from momotaro import fit as FT, data as D, score as SC, sitar as SI
from model.ailsa_craig.baseline_aligned import shape

EXT = os.path.join(ARM, "results", "external")
P6 = os.path.join(ARM, "results", "phase6")
HASHED = ["evaluation/score_external.py", "docs/momotaro_protocol_FROZEN_20261210.md", "momotaro/score.py",
          "momotaro/sitar.py", "momotaro/model.py", "momotaro/fit.py", "momotaro/data.py"]
TARGETS = {"GIF06-F2-CTRL": {"temp_c": 20.0, "start": "turning", "counted": True},
           "MIE01-F5B-NA25": {"temp_c": 25.0, "start": "mature_green", "counted": False,
                              "note": "excluded by X3, shown for completeness"}}


def sha(path):
    data = open(os.path.join(ARM, path), "rb").read().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def primary_fit(series, dry=False):
    f = os.path.join(P6, "e1e2_decision.json")
    if dry and not os.path.exists(f):
        dec = {"outcome": "E1", "note": "dry run before the E1/E2 decision: Phase 6 mode used provisionally"}
    else:
        dec = json.load(open(f))
    if dec["outcome"] == "E1":
        res = json.load(open(os.path.join(P6, "primary_fit.json")))["primary"]
        return {"params": res["params"], "weights": {s["id"]: s["v"] for s in series}}, FT.Spec(), dec
    spec = FT.Spec(ea_fixed=59.0)
    r = FT.fit(series, spec)
    return {"params": r["params"], "weights": r["weights"]}, spec, dec


def naive_level(series):
    w = np.concatenate([s["v"] * s["w"] for s in series]); z = np.concatenate([np.log(s["y"] + D.C_LOG) for s in series])
    return float(np.sum(w * z) / np.sum(w))


def score_one(res, spec, sfit, level, ext, temp_c, start, offset=SC.TURNING_OFFSET):
    t0 = SC.t_start_for(start, sfit, temp_c, offset)
    ym, f_start, _ = SC.model_cold(res, spec, ext["t"], temp_c, t0)
    ys = SI.predict_cold(sfit, ext["t"], temp_c, t0)
    yn = np.full(ext["t"].size, np.exp(level) - D.C_LOG)
    sm, ss, sn = shape(ext["y"], ym), shape(ext["y"], ys), shape(ext["y"], yn)
    d = sm - ss; margin = 0.10 * ss
    out = {"t_start": t0, "f_at_start": f_start, "cold_shape_model": sm, "cold_shape_sitar": ss, "cold_shape_naive": sn,
           "cold_d": d, "cold_margin": margin, "cold_class": SC.classify(d, margin)}
    if ext["t"].size > 2:
        wm, _, um = SC.model_warm(res, spec, ext, temp_c, t0)
        ws, _, us = SC.sitar_warm(sfit, ext, temp_c, t0)
        out.update(warm_model=wm, warm_sitar=ws, warm_d=wm - ws, warm_margin=0.10 * ws,
                   warm_class=SC.classify(wm - ws, 0.10 * ws), warm_params_model=list(um), warm_params_sitar=list(us))
    return out


def run(targets_data, out_path, label, dry=False):
    series = D.load_development()
    res, spec, dec = primary_fit(series, dry)
    sfit = SI.fit_sitar(series, res["params"]["ea"])
    level = naive_level(series)
    out = {"label": label, "e1e2": dec, "ea_used": res["params"]["ea"], "scores": {}}
    for sid, (ext, meta) in targets_data.items():
        row = score_one(res, spec, sfit, level, ext, meta["temp_c"], meta["start"])
        if meta["start"] == "turning":
            row["sensitivity_turning_offset"] = {str(o): score_one(res, spec, sfit, level, ext, meta["temp_c"], "turning", o)
                                                 ["cold_d"] for o in (0.0, 2.0)}
        row.update({k: v for k, v in meta.items() if k not in ("temp_c", "start")})
        out["scores"][sid] = row
    os.makedirs(EXT, exist_ok=True)
    json.dump(out, open(out_path, "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))


def main():
    ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run-dev", action="store_true"); g.add_argument("--score", action="store_true")
    a = ap.parse_args()
    if not os.path.exists(os.path.join(P6, "GATE_OPEN.json")):
        raise SystemExit("fit gate closed")
    if a.dry_run_dev:
        dev = {s["id"]: s for s in D.load_development()}
        pick = {"A3-F2-20C": TARGETS["GIF06-F2-CTRL"], "A3-F2-25C": TARGETS["MIE01-F5B-NA25"]}
        data = {sid: ({"id": sid, "t": dev[sid]["t"], "y": dev[sid]["y"], "z": np.log(dev[sid]["y"] + D.C_LOG),
                       "sd_dig": dev[sid]["sd_dig"]}, meta) for sid, meta in pick.items()}
        run(data, os.path.join(EXT, "dryrun_dev.json"), "DRY RUN on development series (in-sample); not a result", dry=True)
        return
    hashes = json.load(open(os.path.join(EXT, "SCORER_HASHES.json")))
    bad = [p for p in HASHED if hashes.get(p) != sha(p)]
    if bad:
        raise SystemExit(f"hash mismatch, refusing to score: {bad}")
    lock = os.path.join(EXT, "SCORED.lock")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)   # fails if already scored
    os.write(fd, b"scored once\n"); os.close(fd)
    json.dump({"series": list(TARGETS)}, open(D.LOCK, "w"))
    data = {sid: (D.load_external(sid), meta) for sid, meta in TARGETS.items()}
    run(data, os.path.join(EXT, "scored.json"), "EXTERNAL CHECK (exploratory, scored once)")


if __name__ == "__main__":
    main()
