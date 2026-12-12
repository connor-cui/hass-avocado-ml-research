# Independent audit B: database test (scientific design and claims)

AI-written (Claude, audit B), 12 Dec 2026. Done independently: `audit_database_A.md` was not opened. I saw outcome
values only after the preregistered run had been committed. Everything below marked **post hoc** is a sensitivity
analysis and does **not** replace the preregistered result. Scratch scripts and outputs are in
`D:/hass_ripening_db_sources/_audit_dbtest_B/` (`repro.py`, `sens.py`, `tdetail.py`, `extra.py`, `sens_results.json`).

## 0. Integrity checks (all pass)

- SHA-256 values for `protocol_database_test.json`, `score_database.py`, `lot_assignment_task.csv` and the analysis
  CSV match `protocol_database_test_hashes.json` / `input_hash.json`. `lot_assignment.csv` matches the hash in
  `deviations_database_test.json`.
- Commits exist on `main` in the stated order: protocol `df941e5` (23:10), labels `27d490f` (23:32), frozen predictions
  `a440b70` (23:36:19), single scoring run `07004f1` (23:36:58). The freezer read only the value-free task file.
- The value-free agent changed no design field. All ten copied columns are identical between the task file and
  `lot_assignment.csv`.
- I reran `score_database.py`'s own functions and got every number in `results/score_database.json` and the README
  exactly: S 38 blocks/13 sources, H3 −0.035 [−0.132, 0.066], H4 +0.125 [0.007, 0.238], unseen-only and
  eating-ripe-only results, and T = 1 Donadon block.
- Cosmetic: commit `a440b70` says "106 conditions". The npz and json both hold 102.

## 1. Spot-check of lot labels against source Methods (local copies)

I checked about 126 rows from 8 sources at design level, well above the 25 asked for.

| Source (rows) | What the Methods say | Labels |
|---|---|---|
| Arpaia 1993 (0–19, 826–827) | Study 2 harvests = lots; Study 1 six grower lots, stored arms reported only as the 6-lot mean (text: 9.5 d unstored → 5.7 d after 2 wk); 5 °C / 1.1 °C then 20 °C; ≤1.5 lbf | Correct |
| Benitez 2021 (21–29) | One fruit population per replicate drawn from 2 farms; every one of the 9 arms (5/7/9 °C × 20 d, then 17/20/23 °C) shares that mix; 4–5 N | `__pooled` is literally true. But all arms share the same mix, so the contrasts are within one population (see 1a) |
| Vuthapanich 1995 (979–1008) | Location × maturity harvests; 2 fruit/tree unstored, 2 stored 7 °C 3 wk, ripened 22 °C; days to max ethylene | Lots, family and air are correct. The text says "days from harvest", but stored values of 0.9–7.8 d can only be days after removal. Eating-soft was about 5 d after the peak |
| Chaplin 1984 early season (65–80) | 4 L cans ventilated with humidified air; 1/4/7/10 °C, 2–6 wk; Table 3 footnote: days at 20 °C after transfer to peak ethylene/respiration | Correct. The 10 °C 6 wk value of 0 is floored to 0.5. Row 93 (mid-season unstored, "same lot assumed") is a stated judgement call |
| Donadon 2009 Exp I (200, 202–207, 874–879) | Endpoint = days skin appearance score stayed ≥ 3 (Tables 1–2), not softening; 10 °C series still scored 3 at day 21, the last day observed | `shelf_life` is the right family but not a ripening endpoint. **Row 878 (constant 10 °C, 20 d) is right-censored by the 21-d schedule and should have been `fixed_day_or_bound`.** Exp II 1 °C 45 d (0.5 d) is ended by chilling injury |
| Campos-Gutiérrez 2020 (831–839) | 15/30/50 d at 7 °C + 7 d distribution "under refrigeration" (temperature not restated), shelf at 19–20 °C, 4–13 N | Defensible ("single constant" assumes 7 °C) |
| Lemmer 2010 (538–552, 906–908) | RA constant 4–8 °C, 30 d, three MC (maturity) lots; Fig 9 duplicates the 6 °C RA rows | Correct. Duplicates are averaged in `collapse()`; dropping them changes nothing (E4) |
| WUR 2005 (817–823, 1033–1035) | Exp 2: one Spanish consignment, cooled-truck transport, then ripened at 5/10/15/20 °C. Exp 3: CA reefer 26 ± 5 d | Exp 3 "not air" is correct. Exp 2 "not single constant storage" follows the rule literally, but see 1a |

### 1a. Labelling inconsistencies (rules applied unevenly across sources)

1. **Brief pre-steps.** A short step before storage disqualified Dixon 2003 ethylene (24 h at 17 °C), Osuna 2005
   (12 h at 12 °C) and Kok 2010 (16 h at 5.5 °C). Similar steps were called routine handling for Fuentealba (overnight
   5 °C), Quezada (4 °C truck), Woolf (overnight ambient) and Villanueva (uncontrolled truck transport plus mechanical
   tests).
2. **Transport.** Villanueva's uncontrolled truck transport counted as routine, but WUR Exp 2's cooled-truck
   transport, shared by every arm, disqualified the whole experiment.
3. **Pooling.** Some composite lots were labelled pooled even though every arm averages the same fruit population:
   Benitez (2-farm mix), Dixon 2004 harvest-level means of the same 3 orchards (stored and unstored), Mondaca (same 3
   harvests), Osuna 2017. The protocol's literal rule ("lot not a pooled mean") supports excluding them. Its purpose
   (never compare different fruit across conditions) does not.

The agent applied the preregistered wording faithfully, so **the preregistered result stands as preregistered**. The
question is whether a plausible alternative labelling flips a verdict.

### 1b. Post-hoc sensitivity analysis (frozen predictions unchanged, scorer functions unchanged)

| Variant (post hoc) | T blocks/sources: M0 − BLIND; M0 − FIT | S blocks/sources: H3 M0 − BLIND | S: H4 M0 − FIT |
|---|---|---|---|
| V0 preregistered (reproduced) | 1/1: +0.101; +0.101 (uninformative) | 38/13: −0.035 [−0.132, 0.066] ND | +0.125 [0.007, 0.238] **LOSES** |
| V1 Benitez = one composite lot | 4/2: +0.019 [−0.06, 0.10]; +0.099 [−0.01, 0.21] | 41/14: −0.022 ND | +0.124 [0.014, 0.229] LOSES |
| V2a same-pooling composites (Dixon 2004 ×3, Mondaca, Osuna 2017) | unchanged | 43/16: −0.036 ND | +0.085 [−0.026, 0.197] **ND** |
| V2b + built composites (Dixon 2003 st., Arpaia S1, Burdon) | unchanged | 48/18: −0.044 ND | +0.101 [0.000, 0.200] LOSES (borderline) |
| V3 brief pre-steps routine | unchanged | 40/15: −0.033 ND | +0.114 [0.008, 0.218] LOSES |
| V4 WUR Exp 2 admitted (common transport) | 2/2: −0.130 [−0.36, 0.10]; −0.148 [−0.24, −0.05] | unchanged | unchanged |
| V5′ all relabels above (no CA source) | 5/3: −0.108 [−0.36, 0.10]; −0.057 [−0.23, 0.08] | 53/21: −0.034 [−0.098, 0.032] ND | +0.097 [0.011, 0.184] LOSES |
| E1 drop shelf_life (Donadon) | 0 | 36/12: −0.033 ND | +0.131 [0.008, 0.257] LOSES |
| E3 eating_ripe only | 0 | 18/10: −0.047 ND | +0.109 [−0.013, 0.233] **ND** |
| Floor 0.25 d / 1.0 d | – | ND / ND | **ND** [−0.010, 0.238] / LOSES |
| Climacteric values +2 d / +5 d (crude eating-ripe proxy) | – | −0.014 / −0.002 ND | +0.161 / +0.157 LOSES (stronger) |
| Blocks weighted equally (ignores clustering) | – | −0.065 [−0.129, 0.003] ND | +0.165 LOSES |
| Leave one source out (13 runs) | – | ND in all 13 | ND when Chaplin, Fuentealba, Lemmer 2010, Villanueva or Woolf is dropped (5/13) |

ND = NO DIFFERENCE. Brackets = 95% source bootstrap, seed and 10,000 resamples as preregistered. With 2–3 sources the
T intervals are meaningless.

**Readings:**
- **H3 (S, M0 vs BLIND).** NO DIFFERENCE holds under every variant. Robust.
- **H4 (S, M0 loses to FIT-LOSO).** The direction is robust: the difference is +0.085 to +0.165 in every variant. The
  *verdict* is fragile. It flips to NO DIFFERENCE under same-pooling composite lots, eating-ripe only, a 0.25 d floor,
  or dropping any one of 5 of the 13 sources. Report it as "M0 narrowly loses; the sign is consistent, the interval
  barely excludes 0".
- **T (headline).**
  - The only preregistered block is a weak test. Its endpoint is skin appearance, not softening, its 10 °C value is
    right-censored, and readings come every 2 d. Dropping the censored row leaves M0 still worst on that block
    (0.173 vs BLIND 0.104), so no flip.
  - Two eating-ripe within-lot temperature contrasts were excluded only by the rules in 1a: Benitez (3 blocks) and WUR
    Exp 2. On these, M0's block errors are 0.010–0.082 (Benitez) and 0.011 (WUR Exp 2), against BLIND at 0.095–0.373
    and Q10-2 at 0.059–0.142. The descriptive post-hoc picture of the headline is therefore *favourable* to M0, not
    unfavourable.
  - It is still not evidence. It is post hoc, chosen after I saw the values, Benitez is "seen" and WUR "exposed", and
    with 3 sources no verdict is possible. It does show that the T outcome depends on labelling rules, not on data
    scarcity alone. The protocol expected about 5 T sources.

## 2. Is the comparison fair to the mechanism?

- **Endpoint (model ≤15 N vs mixed paper endpoints).**
  - Centring on log days removes *multiplicative* differences between endpoints. It does not remove *additive* ones.
    Climacteric peak comes about 5 d before eating-soft (Vuthapanich), so log contrasts for the peak are inflated.
  - I tested this by adding 2 or 5 d to the climacteric rows. M0 does *worse* against FIT-LOSO, so the endpoint mix
    does not explain the H4 loss.
  - Donadon's appearance endpoint, and its chilling-injury end-points at 1 °C, are outside the model's scope. Dropping
    Donadon does not change H3 or H4.
- **Days from transfer.** Correct for every source I checked (Chaplin Table 3 footnote; Arpaia, Benitez,
  Campos-Gutiérrez, Vuthapanich by implication). Where the model predicts fruit already soft at removal (0.02 d), the
  0.5 d floor treats it the same as observed 0–0.5 d. That is reasonable. The log metric is noisy for observed values
  of 1–2 d read at whole-day resolution (Chaplin late lot), but changing the floor to 1 d leaves the verdicts unchanged.
- **Storage-only blocks** test the model at storage temperatures (0–10 °C), below where it was calibrated. That is a
  fair test of the "storage history" claim and says nothing about the headline. The residual pattern matters more than
  the verdict. Centred residual (observed − predicted, log days) by storage band:

  | Storage band | Residual | Rows |
  |---|---|---|
  | ≤ 2 °C | −0.65 | 12 |
  | 3–5.5 °C | −0.21 | 37 |
  | 6–8 °C | −0.11 | 50 |
  | ≥ 9 °C | **+0.42** | 12 |
  | Unstored | +0.63 | 25 |

  - At ≤2 °C the model's response has the **wrong sign**. It predicts that storage lengthens the time left to ripen
    (1 °C, 42 d: 10.2 d vs 8.0 d unstored; Woolf 0 °C: 15.0 vs 12.3), while fruit actually ripens faster after chilling.
  - At ≥9 °C, and at 8 °C for 30 d (Lemmer 2010: model 1.3 d, observed 6.5 d), it makes **too much** progress.
  - Signed error by source is negative for 6 of 13 sources: Chaplin, Donadon, Lemmer 2005, Lemmer 2010, Woolf,
    Campos-Gutiérrez. "Too weak" describes the average (+0.24), not the mechanism.
- **The single T block** is not a fair test of the headline (see 1b).
- **Source weighting.** Counting Vuthapanich (15 of 38 blocks) once is the right choice for clustered data. Weighting
  blocks equally would favour M0 slightly on H3 and hurt it more on H4.
- **FIT-LOSO "two parameters".**
  - Within a block kind it really has **one** free parameter. In S blocks the ripening-temperature column has zero
    variance after centring, and `fit_loso` drops it. The block intercept is removed by centring for every competitor.
  - k is stable across leave-one-source-out fits (−0.103 to −0.144).
  - It is a legitimate out-of-source benchmark that M0, with zero fitted parameters, may fairly be asked to match. Its
    functional form (monotone thermal time) has no chilling term either; it wins because its average storage effect is
    larger.

## 3. Does the README describe the evidence correctly?

Mostly yes. "Out-of-sample but not fully blind" is accurate, and the T-block warning is good. Sentences that over-claim
or need qualifying:

1. *"Only the unseen-source sub-analysis is blind"* and *"Unseen sources only (5 sources, blind)"*. The value-free
   labeller saw outcome numbers in the source text for **3 of those 5 unseen sources** (Chaplin, Chirinos, Villanueva;
   `deviations_database_test.json`). Write "unseen by the coordinator; the labeller saw some values for 3 of 5 sources".
2. *"The mechanism's signed error is +0.24 … the model makes too little ripening progress during cold storage"* and
   *"the frozen mechanism's storage response is too weak"*. These are true on average only. Wrong sign at ≤2 °C, too
   strong at ≥9 °C, and 6 of 13 sources have negative signed error (section 2). Replace with the residual-by-band
   description.
3. *"A two-parameter rule fitted on other papers predicts storage effects better"*. Say "one-parameter (per block
   type)". Add that the H4 verdict is fragile (CI lower bound 0.007; flips with 5 of 13 single-source deletions,
   eating-ripe only, or a 0.25 d floor).
4. *"The mechanism is not distinguishable from assuming no storage effect"*. Fine, but the protocol requires NO
   DIFFERENCE to be called **inconclusive, not parity**. Say so explicitly for H3.
5. *"Headline (ripening temperature). The database cannot test it."* Write "could not be tested under the preregistered
   eligibility rules". The only qualifying block is appearance-limited with a right-censored 10 °C value. Mention that
   two eating-ripe temperature contrasts (Benitez, WUR Exp 2) were excluded by the pooling and transport rules, and that
   a labelled post-hoc look at them is descriptive only (section 1b).
6. *"On that one block, M0 erred more than BLIND or Q10-2"*. Add the endpoint/censoring caveat in the same sentence, so
   nobody reads it as evidence against the headline.
7. *"cold storage really does shorten the remaining time to ripe"*. Soften to "on average across these sources".
8. Coverage "85% inside nominal 90%" (n = 136). The rows are not independent, and the interval is a union over two
   chambers. "Slightly under-covered" is the most it supports.

## 4. What a journal referee would say (three most important weaknesses)

1. **The headline is untested, and the eligibility rules, not the data, caused that.** The protocol expected about 5 T
   sources and got 1, which is an appearance endpoint with a censored value. Clean eating-ripe temperature contrasts
   were excluded by a literal pooling rule (Benitez) and a transport rule (WUR Exp 2) that was applied unevenly.
   *Fix:* write a versioned amendment, preregistered before any rescoring and labelled as an amendment. It should admit
   composite lots shared by all arms and common pre-ripening transport, and fix the brief-step inconsistency. Better
   still, test on sealed or unseen temperature data or a small own experiment. Keep the original run as the primary
   record.
2. **The S verdicts are fragile and the endpoints heterogeneous.** H4 flips with single-source deletions, the
   eating-ripe-only filter or the floor choice. Climacteric peaks, appearance shelf life and eating-ripe are mixed under
   a metric that removes only multiplicative offsets. *Fix:* report effect sizes with intervals instead of
   BEATS/LOSES labels. Add the jackknife and endpoint-stratified results. Fit a mixed model (source random effect,
   endpoint fixed effect) as a check. Make eating-ripe the primary family in any amendment.
3. **The mechanistic diagnosis is too coarse.** "Too weak in storage" hides a wrong-signed response at ≤2 °C and an
   over-response at ≥9 °C. That pattern points to a missing chilling-stimulated ripening effect and to Arrhenius
   extrapolation below the calibrated range, not to a uniformly slow storage rate. *Fix:* add a residual-by-storage-
   temperature figure with sources marked, and state the model's scope (no chilling-injury or chilling-acceleration
   pathway) in the paper.

Also worth a line in the paper: the database hand check is still pending, and the coordinator and labeller were both
partly exposed to values.

## Verdict

**CONFIRMED WITH CORRECTIONS.** The preregistered pipeline was followed and every reported number reproduces exactly.
Corrections:
- (a) The unseen-only analysis is not fully blind: the labeller saw values for 3 of its 5 sources.
- (b) Replace "storage response too weak / +0.24" with the temperature-dependent residual pattern: wrong sign at ≤2 °C,
  too strong at ≥9 °C, 6 of 13 sources negative.
- (c) Describe FIT-LOSO as one parameter per block type, and H4 as a narrow, fragile loss (direction robust, verdict
  not).
- (d) Call H3 inconclusive, not parity.
- (e) Say T was untestable *under the preregistered rules*. Note that the single block is appearance-limited with a
  right-censored 10 °C value (row 878 should have been a bound), and that Benitez and WUR Exp 2 were excluded by
  unevenly applied pooling and transport rules. Any look at them must be labelled post hoc and descriptive.
- (f) Fix the "106 conditions" commit note (actual 102) in any future write-up.
