# Test B step 3: frozen 6-lab fits (2026-12-13)

AI-written (Claude), at the end of step g of `docs/ailsa_craig_testB_step3_refit_PLAN.md`, beside the frozen protocol. No test-B or test-C value has been opened. Two operational deviations during the run are in the deviations log (12-13 rows: batched run; SITAR df fallback for bootstrap k = 388; directions-check limit 1e-5).

Manifest: `results/ailsa_craig_testB_step3/MANIFEST.json` (SHA-256 `7eb17e87a00bfe9b831bb236d7e945f9ba0b84b6c2b784610571bdeefb6ab0ec`), created 2026-12-13T04:02:06 at git HEAD `3e304b8`, 843 output files hashed. numpy 2.2.6, pandas 2.2.3, scipy 1.15.3.

## Headline frozen quantities (primary training set T22)

| Quantity | Value |
|---|---|
| Development direction, cold primary (d = Gwanpua minus comparator) | Gwanpua better: mean d -0.135, Gwanpua better in 5 of 6 labs |
| Development direction, warm primary (d = Gwanpua minus comparator) | Gwanpua worse: mean d 0.344, Gwanpua better in 1 of 5 labs |
| Development direction, like for like cold (d = Gwanpua minus comparator) | Gwanpua better: mean d -0.024, Gwanpua better in 4 of 6 labs |
| Active Gwanpua stage groups | BR+, MG, all |
| Prior scale tau (cold / warm, 1x) | 0.322 / 0.321 (sensitivity 0.5x and 2x) |
| Equivalence margin D | 0.046375 |
| Jar noise SD (headline SITAR s / Gwanpua sigma sensitivity) | 0.285 / 0.494 |
| Provisional test-C ratio 5-95 %, Gwanpua MG, headline noise | [1.74, 3.00], median 2.34 |
| Provisional test-C ratio 5-95 %, Gwanpua BR+, headline noise | [0.75, 3.40], median 1.88 |
| Provisional test-C ratio 5-95 %, SITAR MG, headline noise | [1.33, 3.00], median 2.00 |
| Provisional test-C ratio 5-95 %, SITAR BR+, headline noise | [1.33, 3.00], median 2.00 |
| Provisional test-C ratio 5-95 %, Gwanpua MG, sensitivity noise | [1.55, 3.29], median 2.29 |
| Provisional test-C ratio 5-95 %, Gwanpua BR+, sensitivity noise | [0.55, 4.00], median 1.89 |
| Provisional test-C ratio 5-95 %, SITAR MG, sensitivity noise | [1.17, 3.40], median 2.00 |
| Provisional test-C ratio 5-95 %, SITAR BR+, sensitivity noise | [1.18, 3.40], median 2.00 |

The test-C intervals are **provisional** (provisional reading schedule, 3 jars); the test-C addendum fixes the real schedule. Leaving out the one draw from bootstrap multiset k = 388 changes no interval end and moves one median by 0.01 (`testC/testc_provisional_without_k388.csv`).

## Sensitivity temperatures (plan step f)

| Set | Cold direction (mean d) | Warm direction (mean d) | Like-for-like cold |
|---|---|---|---|
| T22 (primary) | Gwanpua better (-0.135) | Gwanpua worse (0.344) | Gwanpua better (-0.024) |
| T19 | Gwanpua better (-0.106) | Gwanpua worse (0.067) | Gwanpua better (-0.011) |
| T25 | Gwanpua better (-0.130) | Gwanpua worse (0.383) | Gwanpua better (-0.007) |

No direction reverses under the sensitivity temperatures.

## Code hashes (LF-normalised SHA-256)

| File | SHA-256 |
|---|---|
| `model/ailsa_craig/fit_ac.py` | `94eccf53e0b42e4821c66192bad79917480bc218068079f3678f5a7f8e71be9b` |
| `model/ailsa_craig/evaluate_ac.py` | `799bca4ea1afbf88d4a884077779bacb335e85095885be7f782f6141b99a7806` |
| `model/ailsa_craig/simulate_ac.py` | `a60a52d04360da07740dd4b2596006a2eff0478871e0abe4a3d8dfca237638cd` |
| `model/ailsa_craig/baseline_sitar.py` | `4e1e094dba74189959028181848f4f6dab8c61e74bc6ceba0d2d4cdd805bbba1` |
| `model/ailsa_craig/baseline_meancurve.py` | `502197707571f0f20a2a4d24bf297efc7a5525de1ee93a7a80f28617619b3f8b` |
| `model/ailsa_craig/baseline_funcmean.py` | `bb28e575f299823c71f0296911b0e46411131f9f8912239142bed4a55b904d55` |
| `model/ailsa_craig/baseline_aligned.py` | `3ac0ccade99615dabbe02fd0b9fbf127f4acd0132ac1c819f493023d912f47a6` |
| `model/ailsa_craig/score_testA.py` | `c82747fb21b9271b85b2b89ceb337a1ea77b11d75d1aa824ec7078c71938ede5` |
| `model/ailsa_craig/testB_step3.py` | `9dbf5e911f3158390b758e21fad6a02db8c50804a84fd0e7cfef823133e19db9` |
| data `data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv` | `3b281c28ad0454093451156a048207e1ef7b1badd68634e0c350f9ac215c5703` |

Next: the test-C addendum (reading schedule, jars), then OSF registration and sealed digitisation, both the student's actions.

