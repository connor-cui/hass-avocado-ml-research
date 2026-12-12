# Hass avocado ML research: summary (2 Dec 2026, updated after the direct-ML studies)

This is the one-page entry point. Every analysis below was planned in advance and validated on groups kept apart from training. Each was then audited by two AI agents (an AI adversarial audit, not independent human review). Corrections from review are applied, and each report keeps its errata. Tomato work from earlier in the project is in `model/ml_calibration/` and is outside the current Hass focus.

## What we can claim

1. **ML trained at one storage temperature does not transfer to another unless temperature physics is built in.**
   - Report: [`model/hass_thermal_time`](../model/hass_thermal_time/README.md).
   - Data: 478 fruit from Xavier et al. 2024.
   - Temperature-blind ML forecast the end of shelf life at 10 °C 11.7 days too early.
   - Scaling by the temperature factor from Gwanpua's frozen firmness-pathway prediction (2.6–2.8× between 10 and 20 °C) removed 70–90% of that error. The hue-pathway factor did not.
   - Gwanpua's frozen 10/20 °C prediction was not falsified on this independent harvest (secondary test).
   - **Blind holdout (8 Dec, preregistered, double AI-audited; [`model/hass_blind_holdout`](../model/hass_blind_holdout/README.md)).** On data nobody in the project had seen (Erickson & Yamashita 1964), the frozen factor predicted how much more slowly Hass ripens at 9-18 °C than at about 21 °C.
     - 3 of 4 primary temperatures fell inside the frozen 90% interval (marginal pass).
     - Mean log error was 0.08, against 0.39 for a temperature-blind forecast and 0.14 for a textbook Q10 = 2 rule.
     - Above about 20 °C the factor over-predicts the speed-up (Hopkirk 1994 at 25 °C), and it fails at 30 °C and above, as declared in advance.
     - Scope: these temperatures lie within the model's 5-20 °C calibration range, and the data are one harvest, AI-digitised.
     - Hardest baseline (post hoc): the factor matched or modestly beat Arrhenius rules fitted on the project's own training fruit (mean log error 0.077 vs 0.125). Its edge comes from the mechanism's levelling-off shape, but it is within the reference-day uncertainty: there is a tie if the 21 °C reference is 9 d instead of about 10 d.
   - **Blind holdout 2 (8 Dec; [`model/hass_blind_holdout2`](../model/hass_blind_holdout2/README.md)).** The test used Nthai 2017: 3 batches ripened at 16, 21 and 25 °C after 28 d at 5.5 °C.
     - A warm-side "cap" fitted on the first holdout was refuted: the original factor beat it in 3/3 batches at 25 °C.
     - The cold-side replication did not pass (2/3 batches).
     - On this data the factor ties simple Q10 / fitted Arrhenius rules.
     - **Current headline:** the frozen mechanism factor predicts Hass ripening-time changes between about 9 and 25 °C clearly better than a temperature-blind forecast, but no better than a simple Q10 or fitted Arrhenius rule. Its behaviour above 20 °C is unresolved because the data sets disagree.
   - **Blind holdout 3 (11 Dec; [`model/hass_blind_holdout3`](../model/hass_blind_holdout3/README.md); preregistered, scored once, double AI-audited).** The test used Hopkirk 1994's unseen 1992 table: holds of 10 d at 6, 15, 20 or 25 °C, then ripening at 15-25 °C.
     - **Temperature transfer to a new season FAILED.** After the 6 °C hold, ripening temperature changed 1992 shelf life much less than in 1991 or in the model: Q10 ≈ 1.1 against the model's ≈ 1.9. A temperature-blind rule won (log MAE 0.11 against 0.20 for the frozen factor). Every temperature-aware rule also lost to it, including the same lab's 1991 ratios.
     - **Storage history: INCONCLUSIVE.** After a 15 °C hold, the model's direction was right but its size was badly wrong: shelf-life losses of 65-79% predicted against 9-31% observed.
     - **Two structural findings** (both auditors):
       - The model ripens far too little during a 6 °C hold: about 0.8 d-at-20 °C equivalent, against about 5 observed (post-hoc reading).
       - 25 °C is never faster than 20 °C in either Hopkirk season, whereas the model always says about 1.3× faster.
   - **Refinement part A (11 Dec, exploratory leave-one-data-set-out; [`model/hass_temperature_eval`](../model/hass_temperature_eval/EVALUATION.md)).** Three refinements were compared with the frozen factor: a hierarchical sensitivity multiplier, an equal-weight rule average, and a thermal-time rule. None beat it on point error; it had the lowest fold error in 8 of 9 comparisons. The hierarchical model's better interval score rests on a single point.
   - **Revised headline (11 Dec):**
     - The frozen mechanism factor beats temperature-blind forecasts on 3 of 4 external Hass data sets between about 9 and 25 °C.
     - It ties simple Q10 / fitted Arrhenius rules.
     - It fails on a season with an unusually flat temperature response.
     - Its main systematic errors are too little ripening at cold-storage temperatures and too much speed-up above about 20 °C.
2. **Within one batch, Hass ripening timing is very regular.**
   - Report: [`model/hass_multistate`](../model/hass_multistate/README.md).
   - End of shelf life varies by a coefficient of variation of only 6–13% between fruit.
   - Simple per-temperature medians, and a lookup by stage and day, beat a hidden-Markov Arrhenius model and match or beat the published image CNN.
   - Any per-fruit ML must beat these baselines. A semi-Markov (regular-timing) model is the indicated next structure.
3. **The published Gwanpua firmness model does not fit commercially cold-chained fruit.**
   - Report: [`model/hass_cranfield_firmness`](../model/hass_cranfield_firmness/README.md); data: 360 Cranfield fruit.
   - These fruit soften from day 0. Machine learning beats the model on the training harvest. The comparison across harvests is mixed and exploratory.
4. **Apparent temperature sensitivity of ripening timing (exploratory).**
   - Report: [`model/hass_meta`](../model/hass_meta/README.md).
   - Xavier's harvest gives 58–63 kJ/mol, similar to the firmness-timing value Gwanpua's model implies (about 67).
   - The cross-harvest pooling is too weak to conclude anything (effectively 2 harvests).

5. **Ripening timing has structure a better model can use (exploratory).**
   - Report: [`model/hass_semimarkov`](../model/hass_semimarkov/README.md).
   - A regular-timing (semi-Markov) model beats the scaled-median baseline when forecasting from 20 °C to 10 °C: MAE 1.94 vs 4.34 days.
   - The gain comes from a temperature-independent lag in ripening time, not from per-fruit forecasting. At a known temperature, simple medians still win.
   - Stage durations compensate one another: a fruit slow in one stage catches up later. Together with the lag, this gives two testable hypotheses.
6. **Frozen colour prediction H1 on unseen photos (9,899 photos): not falsified, but fragile.**
   - Report: [`model/hass_independent_harvest/README_H1.md`](../model/hass_independent_harvest/README_H1.md).
   - Observed 10 °C ÷ 20 °C colour-change ratio: 2.94 [2.73, 3.10], inside the frozen interval 2.71–6.65.
   - A one-day shift of the time origin falsifies it (2.55). The dataset paper does not define day 0, so this is not a clean confirmation.

7. **ML placed directly inside the Gwanpua model: amortised simulation-based inference works on simulations and on the barrels it was built around, but failed on an unseen study (Study 2c).**
   - Report: [`model/hass_direct_ml`](../model/hass_direct_ml/README.md). Each study was preregistered and hashed, and the outcomes are reported whatever they were.
   - **Study 2b (met).** A bounded mixture-density neural posterior estimator returns the Gwanpua ethylene parameters for a Hass barrel in 8 ms, against 14–17 minutes for exact MCMC. It is calibrated on 1,000 held-out simulations, with the coverage and rank tests passing. Its medians fall within 0.25 of exact MCMC on the two barrels checked.
     - It is a follow-up designed after the Gaussian version (Study 2) failed its check.
   - **Study 2c (not met, 6 Dec).** A design-conditioned version was frozen and applied to Eaks 1983 Hass, which it had never seen.
     - Calibration on 2,000 simulations passed.
     - Only 2 of 5 exact-MCMC references were adequate (3 needed).
     - On both, the network's log kdiff_ref median was about 1.3 off, against a limit of 0.3.
     - Forecasts from the first 4 readings were worse than the published parameters on 4 of 4 series.
     - An AI adversarial audit (two AI agents) confirmed the verdict. Post-hoc corrections, such as removing stuck MCMC walkers, do not change it.
     - A post-hoc recheck with importance sampling confirmed the MCMC reference on 2 wk 0 °C and found no mode the sampler had missed. The network's error there (1.26) is real.
     - Lesson: passing calibration on simulations did not carry over to a new lab and assay.
   - **Small add-ons (8 Dec, post hoc, AI-audited).**
     - A 2-parameter high-temperature switch-off on ethylene production, and a GP-learned correction of the same term, did NOT meet their rule on Eaks 1978 (leave-one-temperature-out). The model lacks heat suppression, but the data do not identify its form.
     - A fixed 50/50 blend of the GP and mechanistic forecasts is non-inferior to the GP (it did not hurt). Superiority was not shown, and the gain was largely expected by convexity.
     - Learning batch age from a barrel's first readings (Add-on E) did not meet its rule (6% better, 6/10 barrels).
     - The batch-age hierarchy with an established sampler (Study 3c v2) failed its own sampler self-test because of an iteration-budget design error. No real barrel was sampled.
     - An identifiability check showed that kdiff_ref cannot be pinned down from a single barrel. This explains part of the repeated hierarchical failures.
   - **Study 3b (7 Dec, failed at its gate).** A consistent emulator passed (after one disclosed amendment), but the hand-written HMC converged on only 1 of 20 simulated data sets (18 needed).
     - Under the protocol no real barrel was analysed, so whether hierarchical pooling helps is still open.
     - An AI adversarial audit (two AI agents) found no code bug; the failure is computational (a 64-step trajectory cap, separated chains).
   - **Study 3m (6 Dec).** The paper's own barrel mass balance (Eq. 14) was added so mechanistic forecasts make their own barrel gas.
     - Consistently trained mechanistic forecasters then show no difference from a GP with leave-one-barrel-out recalibrated intervals: 4.55 vs 4.36 on the 90% interval score. This is inconclusive, not parity: 10 barrels cannot rule out differences of roughly ±30% (`results_equivalence/tost.json`).
     - They do not beat it.
   - **Study 3i (6 Dec).** Forecasts were re-scored without the leak, driving each held-out barrel by its inlet gas.
     - No mechanistic probabilistic forecaster beat a conformal GP.
     - The mechanistic forecasts were also handicapped by fitting on outlet gas and forecasting on inlet gas, so a fair test needs Gwanpua's headspace mass balance.
   - **P1b (6 Dec).** A shared-parameter fit at 20–25 °C forecasts a large day-1 climacteric at 35–40 °C (17–53× too high) where Eaks 1978 saw suppression.
     - The preregistered rule was too lax to flag it.
   - **P0 scorecard (6 Dec, post hoc).** No difference between Study 3's mechanistic predictive and a conformal GP.
     - Critique showed the leave-one-barrel-out numbers are measured-input replays. Each barrel's own outlet gas was an input, which flattered every forecaster by about 0.8 interval-score units.
   - **P1 detector test on digitised Eaks 1978 (6 Dec).** The preregistered pass (AUC 0.905) did not survive critique.
     - Once a day-0 scoring artefact is removed, the network-based misspecification scores are at chance.
     - Only the plain published-parameter misfit, with no ML, flags the high-temperature series.
   - **Study 1 (conditions 1–2 met on the point rule; the symbolic-law condition not validly evaluable).** A neural softening-rate term inside the Gwanpua firmness equation reaches 80.4 Hz cross-validated error on Cranfield fruit. That matches black-box ML (GP 78.8) and beats the mechanism (93.9). It is the best model on Chile (143.1).
     - It fails on an unseen ethylene treatment (226.7).
     - Its symbolic law is not identifiable.
   - **Study 3 (not met).** A neural emulator plus hierarchical Bayes did not beat one shared refit across held-out barrels (0.138 vs 0.132 nmol/kg/s).

## Withdrawn after review

- "The mechanism transfers better than ML" (Cranfield v1: 300 fruit were counted as 900).
- "Labels alone lose to photos, so deep learning is needed" (a lookup table beats the image CNN at 20 °C and room temperature).
- "Matches Gwanpua's climacteric 59 kJ/mol" (circular comparison).
- "First per-fruit model that beats the strongest baseline" (semi-Markov): only 20 °C → 10 °C passes, and that is a population lag effect, not per-fruit forecasting.
- "The UDE recovers a readable softening law" (two Cranfield treatments share identical inputs; the law's terms change from fold to fold).

## Data assembled

- Xavier 2024 per-fruit stage labels (478 fruit) and **9,899 photos** (10 °C and 20 °C), via a Hugging Face mirror; integrity-checked and hash-verified (`data/external/hass_xavier_2024/PROVENANCE.json`).
- Cranfield laser vibrometry: 300 Spanish and 60 Chilean fruit, plus 103 destructive.
- Integrated master: 140 Hass rows (Gwanpua 2018, Eaks 1983, Mena-Chacón 2025).
- Digitised external cold-storage studies.
- A cross-study registry: `model/hass_meta/hass_registry.csv`.

**Reachable but not downloaded:**
- Reading supply-chain firmness data: cross-sectional, one time point per fruit.

**Blocked or private:** Mendeley on this network, the DeepHS hyperspectral server, and several per-fruit Hass studies whose data are not public.

## Confirmatory evidence so far

**H1 (colour, unseen photos):** not falsified under the project's time convention, but sensitive to an unregistered one-day origin.

**Next step that would be confirmatory:** a new Hass harvest at two or more constant temperatures, with day 0 defined at storage start and forecasts frozen in advance. That would test:
- the lag-plus-Arrhenius timing law;
- stage compensation;
- the colour ratio.

**Blind holdout 4 (11 Dec; Hopkirk 1990 storage series, 20 cells, 2–5 wk at 0–10 C, then 20 C).** Order: protocol hashed `81402f1`, then predictions frozen `b6d4f16`, then two reads agreeing on all 20 cells, then scored once `24eeaef`; double audit and corrections at `2294455`.

The pre-registered rule gave "ADEQUATE", but that verdict came from comparing unequal cell sets. On matched cells the frozen model **lost** to "storage doesn't change shelf life":
- storage duration: 0.28 vs 0.10;
- storage temperature: 0.35 vs 0.15.

Under the protocol's own ripe-at-removal rule, duration is lost under every handling, and the temperature result depends on how that rule is applied.

The model's clear misses:
- it predicts a 6 C shelf-life decline that did not occur;
- it has fruit ripening in 10 C storage about a week too early.

This is about 4–6 effective data points from one season. It counts as evidence against the factor's storage-phase behaviour, not as a confirmation.

## Status

**Methods: not yet research-grade** (see `reports/Hass ML research grade review.md`).
- **Strengths:** preregistration with hashes, grouped validation, an AI adversarial audit, errata, and reporting of every result.
- **Gaps:** home-made samplers and diagnostics; no human reviewer yet; equivalence not testable with 10 barrels; no reproduction package yet.

**Evidence: exploratory beyond one harvest per question.** No external Hass result is confirmatory yet.

## Corrections (12 Dec 2026, AI-written, Claude), from the combined results table

Source: `reports/combined_results_table.md` (`a345d9d`), where every number is traced to its score file. Earlier text above is left as written, and these corrections supersede it.

1. **Headline count (lines about "3 of 4 data sets").** Under the preregistered scoring, the frozen factor beats a temperature-blind forecast on **2 of 4** external data sets:
   - Erickson & Yamashita 1964: 0.077 vs 0.387.
   - Nthai 2017 at 25 °C: 0.170 vs 0.324, better in 3 of 3 batches. At 16 °C its error is lower (0.265 vs 0.384), but that is NO CLEAR DIFFERENCE by the rule.

   It loses on the other 2:
   - Hopkirk 1991: 0.272 vs 0.224.
   - Hopkirk 1992: 0.20 vs 0.11.

   "3 of 4" holds only if 30 °C is dropped from Hopkirk 1991 after scoring (post hoc: 0.166 vs 0.304).
2. **Simple rules.** The factor beat Q10 = 2 and the fitted Arrhenius rules on Erickson 1964 and Hopkirk 1991. On Nthai at 25 °C it was slightly worse than both (0.170 vs 0.141 and 0.150). The fair summary is "ties simple rules": they do as well on average, with no consistent winner.
3. **Warm side (above about 20 °C).** The data sets disagree:
   - At 25 °C on Nthai, the original factor beat the capped version.
   - In both Hopkirk seasons, 25 °C was never faster than 20 °C.

   Treat this as unresolved. Do not say the factor "over-predicts the speed-up" as a general finding.
4. **Storage history.** The model's storage response is wrong in size, and the **direction is not consistent** across tests:
   - Holdout 3 (6 °C hold) suggested too little ripening during the hold.
   - Holdout 4 found the model over-predicting storage loss at 6–10 °C. Its README withdrew the link to holdout 3 as a finding.
   - The database test (13 sources, scored 12 Dec, audits pending) found the observed storage effect larger than predicted on average. There, the model was no better than "no storage effect" and worse than a two-parameter rule fitted on other papers.

   Do not state "too little ripening at cold-storage temperatures" as an established finding.
5. **Holdout 1, 8-day reference.** At an 8 d reference the factor *ties* FIT-T3 (0.2600 vs 0.2603) rather than losing. It loses only to MATCHED-SLOPE, the in-sample oracle, and FIT-T3 on the 12–18 °C subset (`results/posthoc_baseline_checks.json`).
6. **Stale labels in score files.** These files are kept unchanged as records. Their README corrections supersede them:
   - `score.json` prints "FALSIFIED" for the 30–33 °C check, which the protocol says is not a test.
   - `score3.json` lists numbers for void S1 rows.
   - `score4.json` says "ADEQUATE" (not adequate on matched cells).

**Addendum to correction 4 (12 Dec, after both database-test audits).** The database-test clause "found the observed storage effect larger than predicted on average" is withdrawn. That average counted blocks, not sources. Counting sources equally it is near zero (+0.015).

The audited pattern depends on storage temperature:
- **0–2 °C:** the direction is wrong (fruit ripen sooner after storage; the model says later).
- **4–7 °C:** the effect is too weak.
- **8 °C and above:** too strong.

Against the alternatives:
- **vs "no storage effect":** INCONCLUSIVE.
- **vs a one-parameter rule fitted on other papers:** a narrow, fragile loss.

The ripening-temperature headline could not be tested under the database test's preregistered rules. See `model/hass_database_test/README.md` (corrections section).
