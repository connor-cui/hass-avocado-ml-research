# Test A scoring protocol (DRAFT, not frozen)

AI-drafted (Claude), 2026-12-04, as critique fix 17. **Status: draft for review.** The protocol becomes
binding only when you:
1. edit and approve it;
2. fill in the frozen model list in section 2;
3. commit it, record its SHA-256 and the code commit hash in `docs/ailsa_craig_protocol_hashes.md`,
   and push it to GitHub, which gives it a timestamp.

Test A is scored once, after that. Nobody has looked at test-A ethylene values while writing this draft.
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
cluster verdict. Development set changed on 2026-12-05 (10 series / 5 labs); the frozen models must be fitted
on that set.

Limits to state with every result:
- There are effectively **2 independent clusters**, not 4 labs, so no significance test is possible.
  Results are directions and sizes per series and per cluster.
- No temperature is stated. All series are assumed to be at 22 ± 3 C. A ±3 C error changes rates by
  about ×/÷1.28, which is about ±2 d on an 8-day peak.
- The template's form and Q10 = 2 were chosen in exploratory fits that **included test-A curves**.
  Template results on test A, and blends that contain the template, are partly exposed and cannot
  count as independent confirmation.

## 2. Frozen models (fill in before hashing)

Each model is fitted on all development labs (screened set, 2026-12-05: 5 labs, or 4 if ITO21 is excluded) with the code at the frozen commit:
- the Gwanpua parent, as finally chosen on development data (currently "Gwanpua v2": gap-pooled f0,
  empirical warm prior, cold prediction averaged over f0, per-lab weights);
- the baselines: naive, template, and mean curve (h = 2 d);
- at most one addition per task, chosen on development data before hashing: ________ (warm),
  ________ (cold). If no addition passed the repaired rule, write "none".

Nothing is refitted, re-tuned or re-selected after test-A values are opened.

## 3. Predictions

- **Temperature.** Predict at T = 19.0, 19.5, ..., 25.0 C. Weight each temperature by a normal density
  with mean 22 and SD 1.5 (so ±3 C is ±2 SD). The prediction is the weighted mean of
  log(y + 0.1) over that grid.
- **Cold start.** Use no data from the series. f0 comes from the development gaps of its start-stage
  group. The lab scale is 1.
- **Warm start.** Fit f0 (as its gap above the threshold) and the lab scale on the first 2 points,
  with the development priors, at each temperature on the grid. Score points 3 onward.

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

For each task, compare the frozen candidate with the best development baseline (warm: template;
cold: mean curve), and Gwanpua with naive:
- **Consistent with development:** the difference points the same way as on development in **both**
  clusters.
- **Mixed:** it points the same way in one cluster only.
- **Not consistent:** it points the opposite way in both clusters.

No p-values. The result is reported whatever it is, alongside the development results, with the
limits in section 1.

## 6. Steps on scoring day

1. Check out the frozen commit and verify both hashes.
2. Run the scoring script once and save its output and log unchanged.
3. Write the result into a new dated file. Do not edit earlier files.
