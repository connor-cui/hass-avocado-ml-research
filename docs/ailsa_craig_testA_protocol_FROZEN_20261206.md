# Test A scoring protocol (FROZEN 2026-12-06)

AI-drafted (Claude), 2026-12-04, as critique fix 17; revised 2026-12-06 after two independent critiques.
**Status: FROZEN.** Approved by the user on 2026-12-06 in chat ("sure, but preserve every version") in reply to
"Do you want to freeze and hash the test-A protocol now?". This file is the frozen copy of the draft at commit
b3a243b, with the two section-2 blanks filled ("none", the development result) and the section-5 draft choice
confirmed. It is never edited; any later change goes into a new dated file and is logged as a deviation.
SHA-256 and the freeze commit are recorded in `docs/ailsa_craig_protocol_hashes.md`; the push to GitHub gives
the timestamp. Every earlier draft version is kept unchanged in `docs/protocol_versions/testA/`, and the
draft file `docs/ailsa_craig_testA_protocol_DRAFT.md` is left as it was.

Test A is scored once, after this freeze. Nobody has looked at test-A ethylene values while writing this protocol.
Only metadata was read: series IDs, time points, labs and time origins.

## 1. What test A is

| Series | Lab / cluster | Start stage (cold group) | Times (d) | Points | Role |
|---|---|---|---|---|---|
| BAR12-F4B-AC | Barry lab, MSU (with Giovannoni) → **BTI network** | MG | 1-10 daily | 10 | The only full rise; reported separately as well |
| CHY24-F1F-30H | Giovannoni lab, BTI/USDA → **BTI network** | BR+ (breaker time origin) | 0, 5, 10, 15 | 4 | |
| GAR24-F4B-C | Kao-Kniffin lab, Cornell (with Giovannoni) → **BTI network** | BR+ | 1-4 daily | 4 | |
| WAN14-F5B-AC | Ye / Zhang lab, Huazhong Agricultural University → **Huazhong** | BR+ | 0-15, every 3 d | 6 | |

Secondary only (decided 2026-12-05, before any test-A scoring): CHY24-F1F-20H and CHY24-F1F-15H pass every
test-A data rule (protocol screen, `docs/ailsa_craig_protocol_screen.md`) but are very early harvests (20 and
15 DPA) from a lab already in test A. They are scored and reported separately and never enter the headline
cluster verdict.

Development sets (decided 2026-12-05, before any test-A scoring; text corrected 2026-12-06, where section 1
said 5 labs and section 2 said 4):
- **Primary:** `screened_x4_20261205`, 9 series from 4 labs (CAN09, GAM20, MA16, SAL07). ITO21 is excluded
  because it fails screening rule X4 as written. All headline test-A results use models fitted on this set.
- **Sensitivity only:** `screened_20261205`, 10 series from 5 labs (adds ITO21 at an assumed 25 C). The same
  frozen models are fitted on this set as well and scored as a second, clearly labelled row. It never
  replaces or decides the primary result.

Limits to state with every result:
- There are effectively **2 independent clusters**, not 4 labs, so no significance test is possible.
  Results are directions and sizes per series and per cluster.
- No temperature is stated. All series are assumed to be at 22 ± 3 C. A ±3 C error changes rates by
  about ×/÷1.28, which is about ±2 d on an 8-day peak.
- The template's form and Q10 = 2 were chosen in exploratory fits that **included test-A curves**.
  Template results on test A, and blends that contain the template, are partly exposed and cannot
  count as independent confirmation.

## 2. Frozen models (fill in before hashing)

Each model is fitted on all labs of the primary development set (4 labs, section 1) with the code at the frozen
commit, and again on the 5-lab sensitivity set:
- the Gwanpua parent, as finally chosen on development data (currently "Gwanpua v2": gap-pooled f0,
  empirical warm prior, cold prediction averaged over f0, per-lab weights);
- the baselines: naive (constant); template with the cross-validated prior strength; template with the
  hand-set prior (the plan's pre-specified bar); kernel mean curve (h = 2 d); functional mean curve
  (flat ends);
- at most one addition per task, chosen on development data before hashing: **none** (warm), **none**
  (cold). No addition passed the repaired rule in either task or either development set (2026-12-06).

Nothing is refitted, re-tuned or re-selected after test-A values are opened.

## 3. Predictions

- **Temperature.** Predict at T = 19.0, 19.5, ..., 25.0 C. Weight each temperature by a normal density
  with mean 22 and SD 1.5 (so ±3 C is ±2 SD). The prediction is the weighted mean of
  log(y + 0.1) over that grid.
- **Cold start.** Use no data from the series. f0 comes from the development gaps of its start-stage
  group. The lab scale is 1.
- **Warm start (k = 2 only).** At each temperature on the grid, fit each model's two warm parameters on the
  first 2 points and score points 3 onward. The frozen warm priors are:
  - Gwanpua v2: the parent's prior (fix 15: empirical gap prior by start stage from the development gaps,
    SD floor 0.5; lab-scale prior SD 0.6; no prior-strength multiplier);
  - template: peak day mu and log a, prior centred on the development medians with SDs 5 d and 1 log unit,
    times the prior-strength multiplier chosen by leave-one-lab-out on the 4 primary labs (the "CV prior
    strength" bar); the hand-set template uses multiplier 1;
  - kernel mean curve: shift and log offset, SDs 5 d and 1 log unit, CV multiplier as for the template;
  - naive: the mean of the first 2 measured values (linear scale) carried forward; in cold start, the
    development mean of log(y + 0.1).
  The template and both mean curves work on 25 C-equivalent days (Q10 = 2), so each grid temperature only
  rescales their time axis. The exploratory fair-prior variants (`stage5_fairwarm.py`) are not frozen models.

## 4. Scores

1. **Primary, cold: shape score (scale-free).** For each series, centre the log values:
   z = log(y + 0.1) minus its mean over the series' observed times. Do the same for the prediction.
   The score is the RMSE between the centred observed and centred predicted values. This removes
   the unknown lab amplitude.
2. **Primary, warm:** log(y + 0.1) RMSE on points 3 onward.
3. **Reported, not used for decisions:** absolute cold log-RMSE, CRPS, peak-day error and peak-height
   ratio.

Aggregation: per series, then per cluster (BTI network = mean of its 3 series; Huazhong = WAN14).
BAR12 is also reported on its own.

## 5. What counts as a result

For each task, compare the frozen candidate with the best development baseline on the primary set (warm:
template with the cross-validated prior strength; cold: functional mean curve, flat ends), and Gwanpua with
naive. The plan's pre-specified bars (hand-set template; kernel mean curve h = 2 d) are reported beside them.
If both blanks in section 2 are "none", the comparisons are Gwanpua against naive and Gwanpua against the
best baseline. The bars are fixed by name. They were chosen on development absolute log-RMSE; their
development shape scores (section 4) are reported beside the test-A results, and the cold bar is not re-chosen
by shape score (confirmed at freezing, 2026-12-06).

Development direction of each comparison (4-lab primary set; mean per-lab log-RMSE, lower is better):

| Comparison | Warm (k = 2) | Cold |
|---|---|---|
| Gwanpua v2 vs best baseline | worse (0.829 vs template, CV prior, 0.464) | worse (1.127 vs functional mean, 0.840) |
| Gwanpua v2 vs naive | better (0.829 vs 1.310) | worse (1.127 vs 0.936) |

"Consistent with development" therefore means Gwanpua is again worse than the bars (and, in cold start, than
naive); it is not a success criterion for the mechanism. A chance pattern meets "same direction in both
clusters" about a quarter of the time, so results are phrased as consistent or inconsistent with the
development estimate, never as confirmation:
- **Consistent with development:** the difference points the same way as on development in **both**
  clusters.
- **Mixed:** it points the same way in one cluster only.
- **Not consistent:** it points the opposite way in both clusters.

No p-values. The result is reported whatever it is, alongside the development results, with the
limits in section 1.

## 6. Steps on scoring day

0. The scoring script does not exist at freezing. It is written afterwards from this protocol alone, without
   opening test-A ethylene values; its SHA-256 and commit are appended to `docs/ailsa_craig_protocol_hashes.md`
   and pushed before it is run.
1. Check out the frozen commit and verify both hashes.
2. Run the scoring script once and save its output and log unchanged.
3. Write the result into a new dated file. Do not edit earlier files.
