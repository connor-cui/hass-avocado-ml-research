# Plan: fitting the Gwanpua (2018) ethylene model to Ailsa Craig tomato

Written 2026-12-02, before any fitting. Every stage ends with an audit; the next stage starts only
if the audit passes. Research basis: `reports/Fitting Gwanpua model to Ailsa Craig.md` and the
four notes in `research_notes/Fitting Gwanpua model to Ailsa Craig/`.

## Goal and scope

1. Primary: calibrate the **ethylene module** of Gwanpua, Qian & East (2018) (Eqs. 1, 2, 4 with
   Arrhenius Eq. 11) on Ailsa Craig (AC) data and show how well it predicts labs it was not
   fitted on.
2. Secondary: test machine-learning additions, keeping one only if it beats the mechanistic model
   on held-out labs under the decision rule below.
3. Out of scope for AC: the colour (Eqs. 8-10) and firmness (Eqs. 5-7) modules. No AC paper gives
   colour over time on the same fruit, so these modules cannot be calibrated on AC; the existing
   cherry-tomato hue fit is left unchanged.

## Model decisions (from the paper and the research)

| Item | Decision | Reason |
|---|---|---|
| Equations | Eqs. 1, 2, 4, 11 exactly as Gwanpua 2018; reuse `fruit_model`, `arrhenius_rate` from `model/ethylene_model_core.py` (not edited) through a new adapter | AGENTS.md: one mechanistic implementation; the frozen `simulate()` only allows 25 C and days 0-9 |
| Shared kinetic parameters | Vmax, kdiff, kclim, Km_clim (log scale) | Gwanpua 4.4: generic across batches |
| Series parameter | f_clim,0 (logit), one per series | Gwanpua 4.4: batch-specific ripeness at harvest; matches the measured time shift |
| Lab parameter | log scale factor per lab with a Gaussian penalty (SD 0.6, sum-to-zero) | 3-5 fold assay differences; unpenalised scale factors destroy identifiability (Degasperi 2017) |
| Density rho | 1000 kg m-3 (bounds 930-1110 in sensitivity) | measured tomato density; the current 1194.1 is implausible (flagged, not changed in the cherry model) |
| Activation energies | Ea_clim 59 kJ/mol, Ea_diff 19 kJ/mol fixed (transferred avocado values), Ea for Vmax 0 as in the paper | no tomato Ea found; 20-25 C range too narrow to estimate; profile-checked in Stage 3 |
| Initial ethylene | from a small initial efflux phi_0 as in the paper | paper Fig. 1 |
| C2H4_out | 0 (air) | detached fruit in air |
| Error model | Gaussian on log(y + 0.1 uL/kg/h), residual SD estimated | heteroscedastic data spanning 0-20; floor for zeros |
| Weights | equal weight per series (each series' points share weight 1/n) | stops 12-point series dominating |
| Prior/bounds kdiff | start near tomato estimate ~10 d-1 (range 1-50); fit once free, then fixed at 10, 15, 25 as a sensitivity set if it is not identifiable | stem-scar resistance (Cameron & Yang 1982); with fast exchange kdiff and Km_clim trade off |
| Km_clim bounds | 2e-6 to 4e-4 mol m-3 (start 1.2e-5, i.e. ~0.3 uL/L) | tomato ripening threshold ~0.1-1 uL/L (Burg & Burg 1962) |
| Vmax | treat as an ethylene yield (mol m-3; Eq. 2 multiplies df/dt), start ~0.1, bounds 0.003-0.5 | units in the paper's Table 2 read mol m-3 d-1; Eq. 2 implies mol m-3 |

Added after Stage 2 tests (2026-12-02): ripening only starts if Vmax*kclim*f0(1-f0)/(Km_clim + C) > kdiff
at the start. With avocado constants this needs f0 near 0.24 (the paper's value); with tomato's fast
kdiff it needs a small Km_clim. Bounds on f0 and Km_clim must allow this, and a series whose fitted
f0 sits below the take-off threshold is a fit failure, not a "late ripening" prediction.

## Data splits (fixed now, before fitting)

- **Development set (leave-one-lab-out):** detached series with a stated constant temperature,
  8 labs: YOK09 (Okayama, 24 C), SAL07 (Cornell Rose, 20 C), GAM20 MG/BR/EO (MIGAL, 20 C),
  MA16 MG1/MG2/MG3 (CAU Qu, 25 C), ITO21 (NARO, 25 C), LI20-AIR (Zhejiang Chen, 25 C),
  WU26-F2B (Zhejiang Li/Zhao, 25 C), CAN09 MGH/RRH (UC Davis, 20 C; the wounded W arms excluded).
- **Locked test set A (never used for any choice):** detached labs without a stated temperature,
  predicted with T = 22 +/- 3 C: BAR12, CHY24 (30H only; 15H/20H are abnormal-maturity arms, reported
  separately), GAR24, WAN14.
- **Locked test set B (shape only):** all on-vine series. Model anchored at breaker; compare
  log-ratios (B+3/B, B+7/B, peak day after breaker). No scale or shift fitted.
- Excluded: duplicates (DON14, WAN19-F2C), Reject (LUE10), level outlier WAN21B for levels.

## Validation tasks and metrics

- Warm start: for a held-out series, fit only f_clim,0 and the lab scale on its first 2 points,
  predict the rest (mirrors Gwanpua's validation, which refitted only initial quality).
- Cold start: predict a held-out lab from the population (median f_clim,0 per start stage, scale 1).
- Metrics: RMSE on log(y+0.1) (primary), MAPE (for comparison with Gwanpua's 60/19/280%),
  peak-day error, peak-height ratio; equal weight per lab.
- Baselines: (1) naive persistence/mean curve, (2) the empirical shared-shape template with shift
  and scale (already built in `scripts/ailsa_craig/analyse_resemblance.py`).

## Stages (each ends with an audit)

### Stage 1: triple-verify the data
1. Pass 1 (done): each series' overlay QA by its digitiser.
2. Pass 2: an independent agent re-digitises every development and test-A series blind to the
   existing values; flag differences > 2x the stated tolerance or > 5% of the peak.
3. Pass 3: cross-check values against any numbers quoted in the text/tables, units and
   conversions, temperatures, n/SE vs SD, time origins; and a completeness check that every
   ripening metric on the same fruit was extracted (a*, hue, CO2/respiration, firmness, colour index).
4. Audit: discrepancy table; fix or flag; only then freeze `Ailsa_Craig_Integrated.csv` (hash recorded).
Research check: digitisation-error practice (WebPlotDigitizer accuracy studies).

### Stage 2: build and test the simulator
1. Adapter `model/ailsa_craig/simulate_ac.py`: any temperature, any horizon, per-series f_clim,0,
   lab scale; imports the frozen equations.
2. Tests: reproduce the cherry fit exactly when given its constants (parity with `simulate()`),
   mass balance, positivity, 0 < f < 1, Arrhenius at T_ref.
3. Structural/practical identifiability screen: sensitivity matrix, collinearity indices on the
   development design; decide which of Km_clim / kdiff must be fixed or reparameterised.
4. Audit: tests pass; identifiability decision written down with numbers.
Research check: tomato post-peak decline (system-2 shutdown) and whether the model structure can show it.

### Stage 3: fit the mechanistic model
1. Penalised maximum likelihood on the development set; >= 100 Latin-hypercube starts; accept only if
   >= 5 starts reach the best objective (waterfall plot).
2. Profile likelihood for each shared parameter; parameter table with uncertainty (profile CI and
   lab bootstrap).
3. Leave-one-lab-out (8 folds), refitting everything inside each fold; warm- and cold-start scores
   against both baselines.
4. Residual diagnostics by lab, temperature and start stage.
5. Audit (independent reviewer agent + my check): does the mechanism beat the naive baseline? Is it
   at least as good as the empirical template? Are parameters physically plausible? Only then score
   locked test sets A and B once, and record the result.
Research check: whether fitted values are consistent with tomato literature (internal ethylene, kdiff).

### Stage 4: machine-learning additions (only after Stage 3 passes)
Candidates in order (from the research ranking): (1) hierarchical/random-effect version with a small
covariate model for f_clim,0 (start stage, temperature, assay sealing time); (2) stacking of 2-4
mechanistic variants weighted by leave-one-lab-out scores; (3) heavily shrunk residual GP on time and
temperature. UDE/neural-ODE terms excluded (shown to hurt identifiability at this data size).
Decision rule (adapted to 8 development labs): the addition must improve the mean leave-one-lab-out
log-RMSE by at least 10% of the parent's error with a lab-bootstrap interval excluding zero, improve
>= 6 of 8 labs, worsen no lab by more than 3x the margin, pass a covariate-permutation control, and
point the same way on locked test set A. Otherwise reported as "not shown to help".
Audit: independent reviewer re-runs the decision rule from saved predictions.

### Stage 5: report
Write-up with figures (fits per series, leave-one-lab-out predictions, parameter table with
uncertainty, test-set results), update the Google Sheet, and list limitations (transferred Ea,
no AC colour data, digitised literature data, structural post-peak limits).

## Rules carried through every stage
- Never refit on synthetic trajectories as if they were measurements (AGENTS.md).
- No change to `model/ethylene_model_core.py` or the source notebooks.
- Locked test sets are scored once, after the development choices are frozen.
- `.venv` is broken; scripts run with the system Python 3.12 borrowing `.venv` packages; no installs.

## Amendments (dated; earlier text above is left unchanged)

AI-written amendments (Claude), recorded before any locked test is scored. They become binding
only once the user reviews them and freezes them in the hashed tomato protocol.

**2026-12-02, bug fixes (section A of `results/ailsa_craig_fit/method_critique.md`):** see
`results/ailsa_craig_fit/bugfix_audit.md`.
- CHY24-30H: its time origin is breaker (about 4 d after its MG harvest). It keeps the
  breaker origin and is assigned to the breaker-start ("BR+") group for cold-start predictions,
  rather than shifting time by +4 d. All other series were checked: each stage label matches its
  time origin.

**2026-12-03, partial section B:**
- Fix 13, new baseline: a lab-weighted population mean curve on 25 C-equivalent days.
  - Cold: the curve itself. Warm: the curve shifted in time and level to the first 2 points.
  - Bandwidth h = 2 d is primary; h = 1 and h = 4 d are sensitivities only.
  - The three values were tried in the critique after results were seen, so h = 2 d (the middle
    value) is now fixed and is not tuned further.
  - Code: `model/ailsa_craig/baseline_meancurve.py`.
- Fix 14, repaired decision rule (`model/ailsa_craig/stage4_ml.py`):
  - The criteria stay: gain >= 10% of the comparator, >= 6/8 labs improved, no lab worse than 3x
    the margin, and the addition beats its control.
  - The percentile lab bootstrap is replaced by a t(7) 95% interval (lower bound > 0) and an exact
    sign-flip test.
  - Holm adjustment is applied within each task's family of additions vs Gwanpua (ripe, tail,
    stacking, KRR); the adjusted p must be < 0.05.
  - One primary comparison per task, against the best baseline (warm: template; cold: mean
    curve, h = 2 d). The candidate is chosen on the development folds, so it is labelled post hoc.
  - The old-rule verdict is still reported alongside.
- Fix 18: test set B is demoted to an "on-vine plausibility check (descriptive)".
  - It is not validation and no claim rests on it.
  - Breaker must be defined from development data before it is looked at.
  - Report one value per lab, and flag 17-24 h sealed assays.
  - Test B had no pass-2/pass-3 data verification (see `verification_scope_note.md`).
- Still open (not done): fixes 15-17 and 19-30. Test A is to be scored once, by institution
  cluster, after the tomato protocol is hashed and archived.
- 2026-12-05, protocol screen and rule amendment (written before any re-run on the screened set):
  - Development set: YOK09, LI20-F2B-AIR and WU26-F2B-CON excluded (rule X3, fruit kept enclosed without
    ethylene scrubbing); 10 series / 5 labs remain (`docs/ailsa_craig_protocol_screen.md`). Post hoc.
  - Decision rule on development folds: gain >= 10% of the comparator, >= 75% of labs improved (4/5),
    no lab worse than 3x the margin, and the addition beats its control. With 5 labs the smallest exact
    sign-flip p is 0.0625, so p-values, Holm and t intervals are reported but do not decide.
  - Confirmation stays as drafted for test A: same direction in both institution clusters, scored once
    after the protocol is hashed (2 clusters allow no significance test).
  - All studies are re-run under new tags ending `_scr`; the 13-series results remain as provenance and
    serve as the "before screening" comparison.
- 2026-12-05, ITO21 (after the double critique; written before any 4-lab result):
  - ITO21 fails rule X4 as written (its only 25 C sentence describes the firmness fruit). Primary development
    set: 9 series / 4 labs (tags `_x4`). The 5-lab screened set stays as a sensitivity analysis (tags `_scr`).
  - Dev effect rule with 4 labs: gain >= 10 %, >= 3/4 labs improved, no lab worse than 3x the margin, beats its
    control. A method is reported as "works on development folds" only if it meets the rule in both sets.
