# Test B protocol: Amendment 1 (2026-12-12)

Amends `docs/ailsa_craig_testB_protocol_FROZEN_20261212.md` (frozen at 224fa30). Written on the day of the freeze,
**before any test-B or test-C value exists or has been opened**, and before the OSF registration, so the registration
carries both files. Reason: an independent AI second opinion (12-12, deviations log) found that, with the sources now
known (1 eligible unseen cluster, 1 unclear, a 9-paper priority list needing access), the fixed dates would almost
certainly end in "not evaluable", and that the student's own experiment (test C) is the strongest available evidence
and its prediction should be sharper. The student had asked the AI to check that the freeze was the best way forward
and to proceed. One independent critique of this amendment was applied before it was hashed. Models, comparators,
scores, alpha and the exposure rules are **unchanged**.

## A0. Frozen text replaced by this amendment

| Frozen text | Replaced by |
|---|---|
| Summary: "intake closes 2027-02-01; scored once on 2027-03-01" | A1 |
| Section 1: "The intake window closes on **2027-02-01** ..." | A1 |
| Section 6, second bullet ("Scoring happens once, on 2027-03-01 ...") | A1 |
| Section 7 step 5: "On 2027-02-01 the intake manifest ... is hashed" | A1 (hashed when intake closes) |
| Section 7 step 7: "finish by 2027-02-22" | A1 (scoring deadline) |
| Section 8: "Fixed now (the addendum cannot change them): ... the outcomes below" and the "Test C outcomes, fixed now" bullet | A3 (the outcomes are now as in A3; the addendum still cannot change them) |

## A1. When intake closes and test B is scored

- Test B uses literature sources only (section 1 sources 1-3). The own experiment never enters test B (A2).
- **Intake closes** at the earlier of: (a) the day the metadata-only intake manifest first lists **G_cold >= 6**
  eligible clusters, or (b) the hard stop **2027-11-30**. The manifest is hashed and the student signs the
  no-exposure declaration on that day. Sources arriving later go to a later locked test.
- G_cold counts clusters with at least one series eligible for the cold task (>= 3 points); G_warm counts clusters
  with at least one series eligible for the warm task (>= 4 points). Each task's analysis path (section 4: G >= 6
  test; 3-5 estimation; < 3 not evaluable) follows **its own G after the X7 check** done by the firewalled digitiser.
  X7 compares extracted values with the source figure; it is not a judgement on results.
- If G_cold >= 3 when intake closes, steps 6-7 (sealed digitisation, scoring-script review) follow, and test B is
  scored **once**, as soon as they are complete and no later than 8 weeks after intake closes (a later date only by a
  logged deviation before any value is opened). If G_cold < 3, no values are opened.
- The count uses metadata only. Nobody on the project has seen any literature candidate's values, and the count never
  depends on values, so this stopping rule cannot bias the sign-flip test, the estimation path or the e-value.

## A2. The own experiment stays outside test B

The student necessarily sees their own analyser readings, so the experiment cannot meet section 1's unseen-data rule.
It is therefore never counted in test B's G or analysis; it is judged only by test C's registered predictions (A3).
It contributes **exactly one factor** (1 + 0.5 s_j), from its cold lab difference, to the cumulative e-value.

## A3. Test C outcomes (replace the "Test C outcomes, fixed now" bullet of section 8)

Two co-primary outcomes, **reported separately with no combined verdict**:

1. **Cold lab difference:** d = Gwanpua v2 minus SITAR-type cold shape score (the mean of the stage x temperature cell
   differences). Its sign (robust rule of section 4) is the experiment's one e-value factor. One cluster, no
   significance claim.
2. **Temperature-ratio prediction**, per stage (mature green, breaker): the ratio of time to peak at 15 C to that at
   25 C.
   - Before harvest, the test-C addendum registers, for **each** model, a 90 % predictive interval for that ratio,
     built the same way for both: 2,000 simulations; each draws the model's parameters from a lab-level bootstrap over
     the 6 training labs, simulates the addendum's jar count per cell with jar-level noise (the 6-lab development
     residual SD on the log scale, the same for both models) on the planned reading schedule (daily, every 12 h near
     the peak), and finds the peak as the maximum of the jar-mean curve. A simulated peak at the last reading is
     censored and kept at that day (a conservative bound); the share censored is reported. The interval is the 5th to
     95th percentile of the simulated ratios. For SITAR, the Q10 = 2 axis centres its ratio at 2.0.
   - **Overlap** means the two 90 % intervals share any value. The addendum states the overlap per stage before harvest.
   - **Verdict per stage:** observed ratio (peak censoring as above) inside only model X's interval: "favours X";
     inside both: "consistent with both (not discriminating)"; inside neither: "neither". The Gwanpua pass rule of
     section 8 (inside its interval in both stages) is reported unchanged, with the per-stage verdicts beside it.

## A4. Two eligibility calls settled by rule (clarifies section 1)

- **Water-injected or mock-injected control (flag F2, `docs/ailsa_craig_protocol_screen.md`):** kept and labelled, as
  for development and test A; a sensitivity analysis drops F2 clusters. Applies to Zhang/Leng 2009.
- **Institute rule for relatedness to training labs:** the department or research centre of measurement, as written
  in `docs/ailsa_craig_testB_search_protocol.md` section 7 before the search; a whole university counts as one
  institute only when departments are not named. Sensitivity: the university-level reading (which would exclude
  Zhang/Leng 2009 as related to dev lab MA16) is reported beside it.

## A5. Work order (amends section 7)

- Step 3 (6-lab refits frozen by hash, development directions, D, prior scales) goes ahead now, because test C's
  registered prediction needs the frozen fits.
- Steps 6-7 wait for intake to close with G_cold >= 3 (A1).
