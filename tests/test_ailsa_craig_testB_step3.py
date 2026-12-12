"""Tests for the test-B step-3 training-set registry and driver (AI-written, Claude, 2026-12-12)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import testB_step3 as S  # noqa: E402

PROBE = ("import sys, json; sys.path.insert(0, '.'); from model.ailsa_craig import fit_ac as F; "
         "ss = F.load_series(F.DEV_SERIES); print(json.dumps({'set': F.DEV_SET_ID, 'sfx': F.RUN_SUFFIX, "
         "'ids': [s['id'] for s in ss], 'labs': [s['lab'] for s in ss], 'temps': [s['temp'] for s in ss], "
         "'y0': [float(s['y'][0]) for s in ss]}))")


def probe(dev_set):
    env = dict(os.environ, AC_DEV_SET=dev_set, PYTHONWARNINGS="ignore")
    r = subprocess.run([sys.executable, "-I", "-c", PROBE], cwd=ROOT, env=env, capture_output=True, text=True,
                       check=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


class Registry(unittest.TestCase):
    def test_existing_sets_unchanged(self):
        x4 = probe("screened_x4_20261205")
        self.assertEqual(len(x4["ids"]), 9)
        self.assertEqual(sorted(set(x4["labs"])), ["CAN09", "GAM20", "MA16", "SAL07"])
        self.assertEqual(x4["sfx"], "_x4")
        scr = probe("screened_20261205")
        self.assertEqual(len(scr["ids"]), 10)
        self.assertIn("ITO21-F3C-WT", scr["ids"])

    def test_testB_sets(self):
        x4 = probe("screened_x4_20261205")
        for T, sfx in ((22, "_b6"), (19, "_b6t19"), (25, "_b6t25")):
            b = probe(f"testB_train6_T{T}_20261212")
            self.assertEqual(b["sfx"], sfx)
            self.assertEqual(len(b["ids"]), 13)
            self.assertEqual(b["ids"][:9], x4["ids"])
            self.assertEqual(b["y0"][:9], x4["y0"])
            self.assertEqual(sorted(set(b["labs"])), ["BTI", "CAN09", "GAM20", "HZAU", "MA16", "SAL07"])
            extra = dict(zip(b["ids"][9:], zip(b["labs"][9:], b["temps"][9:])))
            self.assertEqual(extra, {"BAR12-F4B-AC": ("BTI", T), "CHY24-F1F-30H": ("BTI", T),
                                     "GAR24-F4B-C": ("BTI", T), "WAN14-F5B-AC": ("HZAU", T)})
            self.assertNotIn("CHY24-F1F-20H", b["ids"])


class SitarRule(unittest.TestCase):
    def test_rerun_with_12_starts_when_starts_disagree(self):
        calls = []

        def fake(train, df, n_starts=4, seed=0):
            calls.append(n_starts)
            return {"starts_agree": 1 if n_starts == 4 else 7}
        with mock.patch.object(S.BS, "fit_sitar", side_effect=fake):
            f = S.fit_sitar_rule([])
        self.assertEqual(calls, [4, 12])
        self.assertTrue(f["rerun12"])
        self.assertEqual(f["starts_agree_4"], 1)

    def test_no_rerun_when_two_agree(self):
        with mock.patch.object(S.BS, "fit_sitar", return_value={"starts_agree": 2}) as m:
            f = S.fit_sitar_rule([])
        self.assertEqual(m.call_count, 1)
        self.assertFalse(f["rerun12"])


class TestC(unittest.TestCase):
    def test_sitar_ratio_is_two_without_noise(self):
        sched = np.arange(0.0, 21.0001, 0.5)
        js = {"b_bar_nostage": 1.0}
        h = lambda x: -(np.asarray(x) - 3.0) ** 2        # peak at t25 = 3, so t = 4 d at 25 C and 8 d at 15 C
        p25 = S.peak(np.exp(S.sitar_curve(js, h, sched, 25.0)), sched)
        p15 = S.peak(np.exp(S.sitar_curve(js, h, sched, 15.0)), sched)
        self.assertEqual((p25[0], p15[0]), (4.0, 8.0))
        self.assertEqual(S.ratio_from_peaks(p15, p25), 2.0)

    def test_censoring_and_first_reading(self):
        sched = np.array([0.0, 1.0, 2.0, 3.0])
        self.assertEqual(S.peak(np.array([1, 2, 3, 4.0]), sched), (3.0, True, False))
        self.assertEqual(S.peak(np.array([5, 2, 3, 4.0]), sched), (0.0, False, True))
        self.assertEqual(S.ratio_from_peaks((3.0, True, False), (1.0, False, False)), 3.0)
        first = (0.5, False, True)                      # 25 C peak at the first reading, even if t > 0
        self.assertEqual(S.ratio_from_peaks((6.0, False, False), first), float("inf"))

    def test_quantile_with_inf(self):
        v = np.r_[np.arange(1.0, 99.0), [np.inf, np.inf]]
        finite = np.r_[np.arange(1.0, 99.0), [1e9, 1e9]]     # same order statistics below the top two
        self.assertEqual(S.quantile_inf(v, 0.05), float(np.quantile(finite, 0.05)))
        self.assertEqual(S.quantile_inf(v, 0.99), float("inf"))
        w = np.random.default_rng(0).normal(size=2000)
        for p in (0.05, 0.5, 0.95):
            self.assertAlmostEqual(S.quantile_inf(w, p), float(np.quantile(w, p)), places=12)

    def test_draw_order(self):
        F = S.F
        ids = [i for i in F.DEV_SERIES_PRE_SCREEN if i not in F.DEV_SETS[S.PRIMARY_SET][0]] + F.TESTB_TRAIN_EXTRA
        with mock.patch.object(F, "DEV_SET_ID", S.PRIMARY_SET), mock.patch.object(F, "DEV_SERIES", ids):
            labs, ms, order = S.draws()
        self.assertEqual(labs, ["BTI", "CAN09", "GAM20", "HZAU", "MA16", "SAL07"])
        self.assertEqual(len(ms), 2000)
        seen = []
        for m in ms:
            if m not in seen:
                seen.append(m)
        self.assertEqual([order[m] for m in seen], list(range(len(seen))))
        self.assertLessEqual(len(order), 462)


class Margin(unittest.TestCase):
    def test_D_from_saved_outputs(self):
        s, s4, _ = S.margin_score()
        self.assertAlmostEqual(s, 0.463749, places=6)
        self.assertAlmostEqual(round(0.1 * s, 6), 0.046375, places=9)
        self.assertAlmostEqual(s4, 0.4933, places=3)


if __name__ == "__main__":
    unittest.main()
