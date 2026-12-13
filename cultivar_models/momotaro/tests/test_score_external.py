"""evaluation/score_external.py end to end in temporary folders (review_20261213_score_external item 13; second
review items 5, 9). AI-written (Claude), 2026-12-13.

D.SEALED, D.LOCK and the scorer's P6, EXT and ARRAYS are pointed at a temporary folder holding development-derived
CSVs in the sealed final format under the two sealed IDs, a fake Phase 6 file (every fit at the reference parameters
of evaluation/eval_time_re.centre_params at Ea 59, with E1 criteria and D1-D3 checks) and a fake E1/E2 decision. The
real sealed folder is never touched. The repository precondition checks are skipped only through
score(check_repo=False), which refuses the real folders.
Run as a script: python -I tests/test_score_external.py
"""
import sys, io, json, hashlib, tempfile, unittest, importlib.util, inspect, contextlib
from pathlib import Path
ARM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ARM))
import momotaro  # noqa: F401
import numpy as np
import pandas as pd
from scipy.special import logit
from momotaro import fit as FT, data as D, model as M

_spec = importlib.util.spec_from_file_location("score_external", ARM / "evaluation" / "score_external.py")
SE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SE)

TMP_PARENT = Path(r"D:\Connor's_Drive\Codex_Editing_downloads\momotaro\test_tmp")
GIF, MIE = "GIF06-F2-CTRL", "MIE01-F5B-NA25"
REAL = {"SEALED": D.SEALED, "LOCK": D.LOCK, "P6": SE.P6, "EXT": SE.EXT, "ARRAYS": SE.ARRAYS,
        "SEALED_SHA256": dict(SE.SEALED_SHA256)}
CLASSES = {"better", "worse", "no clear difference"}


def reference_params(series, spec):
    p = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": 59.0,
         "log_sigma": np.log(0.15)}
    for n in FT.layout(series, spec)[1]:
        if n.startswith("f0:"): p[n] = float(logit(0.24))
        if n.startswith("ls:"): p[n] = 0.0
    return p


def phase6_fixture(series):
    """Every fit passes its checks and the E1 criteria pass, so E1/primary is the consistent decision."""
    weights = {s["id"]: s["v"] for s in series}

    def entry(spec, **extra):
        return {"params": reference_params(series, spec), "weights": weights, "success": True, "at_bound": {},
                "objective": 0.0, **extra}

    def profile(c):
        return {"lo": c - 1.0, "hi": c + 1.0, "prior_free_min": c, "cut_lo": False, "cut_hi": False}

    def passing(names):
        return {"no_free_parameter_at_bound": True, "finite_profile_interval": {n: True for n in names}}

    return {"primary": entry(FT.Spec()), "e1": {k: True for k in SE.E1_CRITERIA},
            "profile_log_theta": profile(np.log(M.AC["theta25"])),
            "profile_log_kclim": profile(np.log(M.AC["kclim25"])),
            "e2_refit": entry(SE.spec_for("e2_refit"), checks=passing(("log_theta", "log_kclim"))),
            "fallback": entry(SE.spec_for("fallback"), checks=passing(("log_kclim",))),
            **{k: entry(SE.spec_for(m, per_series_f0=True)) for m, k in SE.PER_SERIES_KEYS.items()}}


def e1_fails(pf):
    pf["e1"]["criterion_3_not_at_bound"] = False


def e2_refit_fails(pf):
    e1_fails(pf)
    pf["e2_refit"]["checks"]["no_free_parameter_at_bound"] = False


def sealed_like(dev, sid, shift, extra_rows=()):
    keep = dev["t"] >= shift
    df = pd.DataFrame({"series_id": sid, "t_d": dev["t"][keep] - shift, "y_uL_kg_h": dev["y"][keep],
                       "sd_dig_log": dev["sd_dig"][keep], "flag": "within_tolerance"})
    rows = [{"series_id": sid, "t_d": t, "y_uL_kg_h": y, "sd_dig_log": 0.02, "flag": "within_tolerance"}
            for t, y in extra_rows]
    return pd.concat([df, pd.DataFrame(rows)], ignore_index=True)


def make_env(root, decision=None, wrong_hash_for=None, edit=None):
    root = Path(root)
    p6, ext, sealed = root / "phase6", root / "external", root / "sealed"
    for d in (p6, ext, sealed):
        d.mkdir(parents=True)
    ser = D.load_development()
    pf = phase6_fixture(ser)
    if edit:
        edit(pf)
    dec = decision or {"outcome": "E1", "model_key": "primary", "reason": "test fixture"}
    for name, obj in (("GATE_OPEN.json", {"test": True}), ("primary_fit.json", pf), ("e1e2_decision.json", dec)):
        (p6 / name).write_text(json.dumps(obj))
    dev = {s["id"]: s for s in ser}
    sealed_like(dev["A3-F2-20C"], GIF, 5.0, [(np.nan, 1.0), (-0.01, float(dev["A3-F2-20C"]["y"][0]))]) \
        .to_csv(sealed / f"{GIF}.csv", index=False)
    sealed_like(dev["A1-F2-T1"], MIE, 0.0).to_csv(sealed / f"{MIE}.csv", index=False)
    hashes = {sid: hashlib.sha256((sealed / f"{sid}.csv").read_bytes()).hexdigest() for sid in (GIF, MIE)}
    if wrong_hash_for:
        hashes[wrong_hash_for] = "0" * 64
    return {"SEALED": sealed, "LOCK": ext / "SCORING_LOCK.json", "P6": p6, "EXT": ext,
            "ARRAYS": root / "outside_repo" / "scored_arrays.json", "SEALED_SHA256": hashes}


def use(env):
    D.SEALED, D.LOCK = env["SEALED"], env["LOCK"]
    SE.P6, SE.EXT, SE.ARRAYS, SE.SEALED_SHA256 = env["P6"], env["EXT"], env["ARRAYS"], env["SEALED_SHA256"]


def quietly(fn, *args, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*args, **kw)


def run_score():
    return quietly(SE.score, check_repo=False)


def tmpdir():
    parent = TMP_PARENT if TMP_PARENT.drive and Path(TMP_PARENT.drive + "\\").exists() else None
    if parent:
        parent.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=parent, ignore_cleanup_errors=True)


class ScoreExternal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tmpdir()
        cls.env = make_env(Path(cls.tmp.name) / "run")
        use(cls.env)
        cls.out = run_score()

    @classmethod
    def tearDownClass(cls):
        use(REAL)
        cls.tmp.cleanup()

    def setUp(self):
        use(self.env)

    def test_full_score_path(self):
        ext = self.env["EXT"]
        scored = json.loads((ext / "scored.json").read_text())
        self.assertEqual(scored, json.loads(json.dumps(SE.jsonable(self.out))))
        self.assertIn("check", scored["label"]); self.assertNotIn("test", scored["label"])
        self.assertEqual(list(scored["scores"]), [GIF, MIE])
        self.assertEqual(scored["write_errors"], [])
        for sid, row in scored["scores"].items():
            self.assertNotIn("error", row, row.get("error"))
            self.assertIn(row["cold"]["class"], CLASSES)
            self.assertIn(row["warm"]["class"], CLASSES)
            self.assertNotIn("y", row)
            self.assertTrue(0 < row["f_at_start"] < 1)
            for name, block in row["sensitivities"].items():
                self.assertIn(block["class"], CLASSES, name)
                self.assertTrue(block["fit_success"], name)
        gif, mie = scored["scores"][GIF], scored["scores"][MIE]
        self.assertEqual(gif["role"], "1 exploratory external lab (not counted as G)")
        self.assertEqual(mie["role"], "excluded by X3, shown for completeness")
        self.assertEqual(set(gif["sensitivities"]),
                         {"turning_offset_0", "turning_offset_2", "sitar_df4", "sitar_df6", "per_series_f0"})
        self.assertEqual(set(mie["sensitivities"]), {"sitar_df4", "sitar_df6", "per_series_f0"})
        self.assertAlmostEqual(gif["t_start"], scored["t_br_20C"] + 1.0)
        self.assertAlmostEqual(gif["sensitivities"]["turning_offset_2"]["t_start"], scored["t_br_20C"] + 2.0)
        self.assertEqual(mie["t_start"], 0.0)
        self.assertEqual(gif["cleaning"], {"rows": gif["n_points"] + 1, "dropped_non_finite": 1, "t_clipped_to_0": 1,
                                           "sd_dig_finite_positive": True})
        self.assertEqual(set(scored["sitar"]), {"4", "5", "6"})
        self.assertTrue(any("registered" in k for k in scored["not_applied"]))
        self.assertEqual(scored["per_series_f0_fit"]["key"], "per_series_f0")
        self.assertTrue(scored["decision_checks"]["e1_criteria"]["criterion_3_not_at_bound"])
        self.assertEqual(set(scored["versions"]), {"python", "numpy", "scipy", "pandas"})
        arrays = json.loads(self.env["ARRAYS"].read_text())
        self.assertEqual(len(arrays["series"][GIF]["t"]), gif["n_points"])
        self.assertIn("warm_model", arrays["series"][MIE])
        lock = json.loads((ext / "SCORED.lock").read_text())
        self.assertEqual(lock["hashes"], scored["hashes"])
        self.assertEqual(lock["versions"], scored["versions"])
        self.assertIn(f"{SE.ARM_REL}/results/phase6/e1e2_decision.json", lock["hashes"])
        self.assertIn("model/ailsa_craig/fit_ac.py", lock["hashes"])
        self.assertFalse(self.env["LOCK"].exists())
        self.assertTrue((ext / "SCORING_LOCK.used.json").exists())

    def test_once_only(self):
        before = (self.env["EXT"] / "scored.json").read_bytes()
        with self.assertRaises(SystemExit):
            run_score()
        self.assertEqual((self.env["EXT"] / "scored.json").read_bytes(), before)
        with self.assertRaises(PermissionError):
            D.load_external(GIF)

    def test_not_computable(self):
        self.assertEqual(SE.verdict(np.nan, 0.1)["class"], "not computable")
        self.assertEqual(SE.verdict(0.0, np.nan)["class"], "not computable")
        y = np.array([0.1, 1.0, 5.0, 2.0])
        block = SE.cold_block(y, y * 1.1, np.array([0.1, np.nan, 5.0, 2.0]))
        self.assertEqual(block["class"], "not computable")
        self.assertIsNone(SE.jsonable(block)["d"])
        v = {"model": "chosen", "sitar_df": 4, "turning_offset": 1.0, "t_br": np.nan, "t_start": np.nan, "state": None,
             "fit_success": True}
        self.assertEqual(SE.sensitivity_block({}, v, np.arange(4.0), y, 20.0)["class"], "not computable")

    def test_validate(self):
        ext = {"t": np.array([-0.01, 1.0, 2.0, np.nan]), "y": np.array([1.0, 2.0, 3.0, 4.0]),
               "sd_dig": np.full(4, 0.02)}
        out, cleaning = SE.validate(ext, GIF, [GIF] * 4)
        self.assertEqual(out["t"].tolist(), [0.0, 1.0, 2.0])
        self.assertEqual(cleaning, {"rows": 4, "dropped_non_finite": 1, "t_clipped_to_0": 1,
                                    "sd_dig_finite_positive": True})
        self.assertFalse(SE.validate(dict(ext, sd_dig=np.zeros(4)), GIF, [GIF] * 4)[1]["sd_dig_finite_positive"])
        with self.assertRaisesRegex(ValueError, "does not match"):
            SE.validate(ext, GIF, [MIE] * 4)
        with self.assertRaisesRegex(ValueError, "-0.1"):
            SE.validate(dict(ext, y=np.array([1.0, -0.2, 3.0, 4.0])), GIF, [GIF] * 4)
        with self.assertRaisesRegex(ValueError, "< 3"):
            SE.validate({k: v[:2] for k, v in ext.items()}, GIF, [GIF] * 2)

    def test_preconditions_refuse_without_recorded_hashes(self):
        self.assertIs(inspect.signature(SE.score).parameters["check_repo"].default, True)
        with self.assertRaisesRegex(SystemExit, "SCORER_HASHES.json"):
            SE.preconditions()

    def test_bypass_refuses_real_folders(self):
        D.SEALED = REAL["SEALED"]
        with self.assertRaisesRegex(SystemExit, "temporary test folders"):
            run_score()
        use(self.env)
        SE.EXT = REAL["EXT"]
        with self.assertRaisesRegex(SystemExit, "temporary test folders"):
            run_score()

    def test_hash_list_covers_imports(self):
        self.assertEqual([m for m in SE.unhashed_modules() if not m.endswith("tests/test_score_external.py")], [])

    def test_hash_normalises_crlf(self):
        a, b = Path(self.tmp.name) / "lf.txt", Path(self.tmp.name) / "crlf.txt"
        a.write_bytes(b"x = 1\ny = 2\n"); b.write_bytes(b"x = 1\r\ny = 2\r\n")
        self.assertEqual(SE.sha(a), SE.sha(b))

    def test_differences(self):
        a = {"x": 1.0, "c": "better", "v": [1.0, None]}
        self.assertEqual(list(SE.differences(a, {"x": 1.0 + 1e-9, "c": "better", "v": [1.0, None]})), [])
        self.assertEqual(len(list(SE.differences(a, {"x": 1.01, "c": "worse", "v": [1.0]}))), 3)


class FailSafety(unittest.TestCase):
    def setUp(self):
        self.tmp = tmpdir()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        use(REAL)
        self.tmp.cleanup()

    def test_refuses_before_the_lock(self):
        def e2(key):
            return {"outcome": "E2", "model_key": key, "reason": "x"}

        def edit(*fns):
            return lambda pf: [f(pf) for f in fns]

        def set_(entry, name, value):
            return lambda pf: pf[entry]["params"].__setitem__(name, value)

        cases = [({"outcome": "E3", "model_key": "primary", "reason": "x"}, None, "unknown"),
                 ({"outcome": "E1", "model_key": "fallback", "reason": "x"}, None, "unknown"),
                 (None, lambda pf: pf["primary"].__setitem__("success", False), "did not succeed"),
                 (None, e1_fails, "E1 criteria are not all passed"),
                 (e2("e2_refit"), None, "E2 named"),
                 (e2("e2_refit"), edit(e1_fails, set_("e2_refit", "ea", 58.9)), "Ea 58.9"),
                 (e2("e2_refit"), edit(e1_fails, set_("per_series_f0_e2_refit", "ea", 20.3)),
                  "per_series_f0_e2_refit"),
                 (e2("e2_refit"), e2_refit_fails, "fails D1-D3"),
                 (e2("fallback"), e1_fails, "fallback named"),
                 (e2("fallback"), edit(e2_refit_fails, set_("per_series_f0_fallback", "log_theta", 0.0)),
                  "per_series_f0_fallback")]
        for i, (dec, fix, message) in enumerate(cases):
            env = make_env(self.root / str(i), dec, edit=fix)
            use(env)
            with self.assertRaisesRegex(SystemExit, message):
                run_score()
            self.assertFalse((env["EXT"] / "SCORED.lock").exists())
            self.assertFalse(env["LOCK"].exists())
        env = make_env(self.root / "stale")
        use(env)
        env["LOCK"].write_text("{}")
        with self.assertRaisesRegex(SystemExit, "SCORING_LOCK.json exists"):
            run_score()
        self.assertFalse((env["EXT"] / "SCORED.lock").exists())

    def test_error_in_one_target_keeps_the_other(self):
        env = make_env(self.root / "bad_gif", wrong_hash_for=GIF)
        use(env)
        out = run_score()
        self.assertIn("recorded final hash", out["scores"][GIF]["error"])
        self.assertNotIn("error", out["scores"][MIE])
        self.assertTrue((env["EXT"] / "SCORED.lock").exists())
        self.assertFalse(env["LOCK"].exists())
        self.assertTrue((env["EXT"] / "SCORING_LOCK.used.json").exists())
        arrays = json.loads(env["ARRAYS"].read_text())
        self.assertEqual(list(arrays["series"]), [MIE])

    def test_e2_fallback_end_to_end(self):
        def fallback_case(pf):
            e2_refit_fails(pf)
            pf["per_series_f0_fallback"]["success"] = False

        env = make_env(self.root / "e2", {"outcome": "E2", "model_key": "fallback", "reason": "test fixture"},
                       edit=fallback_case)
        use(env)
        quietly(SE.dry_run)
        dry = json.loads((env["EXT"] / "dryrun_dev.json").read_text())
        self.assertEqual(dry["model_key"], "fallback")
        out = SE.jsonable(run_score())
        self.assertEqual(out["model_key"], "fallback")
        self.assertEqual(out["ea_used"], 59.0)
        self.assertAlmostEqual(out["spec"]["theta_fixed"], M.AC["theta25"])
        self.assertEqual(out["spec"]["ea_fixed"], 59.0)
        self.assertEqual(out["per_series_f0_fit"]["key"], "per_series_f0_fallback")
        self.assertIn("fallback_checks", out["decision_checks"])
        for sid, row in out["scores"].items():
            self.assertNotIn("error", row, row.get("error"))
            self.assertIn(row["cold"]["class"], CLASSES)
            psf = row["sensitivities"]["per_series_f0"]
            self.assertEqual((psf["class"], psf["reason"], psf["fit_success"]), ("not computable", SE.UNCONVERGED, False))
            self.assertIsNotNone(psf["d"])
            self.assertIn(row["sensitivities"]["sitar_df4"]["class"], CLASSES)


if __name__ == "__main__":
    unittest.main(verbosity=2)
