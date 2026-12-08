# Manuscript scaffold: Ailsa Craig ethylene model transfer (for the student to write)

AI-prepared (Claude), 2026-12-08. **This is a scaffold, not a manuscript.** It fixes the structure, every number,
table and figure, and the points each section must make, so the paper can be written in the student's own words.
Bullets are notes, not sentences to paste. Every number links to its file through
`docs/ailsa_craig_evidence_pack.md`. Structure follows what in silico Plants and TRIPOD+AI ask of a model-validation
paper (independent test data, per-cluster results, open data and code, AI-use disclosure).

Working title options (pick or rewrite): "Transferring an avocado ethylene model to tomato: a pre-specified
external test across laboratories"; "Does a mechanistic ripening model travel? Avocado-to-tomato transfer tested
on published Ailsa Craig ethylene curves".

Target length: about 4,000-5,000 words + 4-5 figures (in silico Plants original article; Journal of Emerging
Investigators is shorter, about 2,500-3,500 words; check the current guide before writing).

---

## Abstract (about 250 words; write last)

Points, in this order:
- Problem: fruit ripening models are built for one fruit and rarely tested on another, or across labs.
- What was done: Gwanpua et al. (2018) avocado ethylene model (2 states), refitted once for tomato, per-batch
  starting state; 9 published Ailsa Craig curves from 4 labs for development; pre-specified, hash-frozen, once-only test on
  2 further lab clusters.
- Main result with the number: cold-start curve-shape error 0.49 vs 0.83-0.96 (BTI network) and 0.29 vs
  0.69-0.86 (Huazhong) against the pre-specified baselines.
- The limits in the same breath: 2 clusters (direction only, smallest exact p = 0.25), mixed warm start, not
  better on development, a standard SITAR-type curve was better on development.
- One-sentence meaning and what test B needs.

## 1. Introduction (about 700 words)

- Why ethylene timing matters for tomato postharvest handling (1-2 citations).
- Mechanistic vs empirical ripening models; the avocado model chosen and why (Gwanpua 2018 Eqs. 1, 2, 4, 11).
- Transfer literature: shared kinetics + per-batch starting state (Schouten 2018 mango; Tijskens' biological shift
  factor; Hertog 2004 tomato biological age).
- Gap: in our literature search we found no fruit ethylene model tested across independent labs (describe the search:
  databases, terms, date; gaps report, mechanistic-models note).
- Hypothesis, stated as tested: the transferred structure forecasts the shape of a new lab's ethylene curve from
  its start stage better than averaged empirical curves.

## 2. Methods

### 2.1 Data (Table 1)
- Sources: published figures, digitised; inclusion rules X1-X7 (`docs/ailsa_craig_protocol_screen.md`).
- Development 9 series / 4 labs (CAN09, GAM20, MA16, SAL07); 5-lab sensitivity set adds ITO21 (assumed 25 C).
- Test A: BAR12, CHY24-30H, GAR24 (BTI network) and WAN14 (Huazhong); 2 secondary early-harvest series.
- Digitisation checks: blind second pass, 96 logged corrections, per-point digitisation SD in the likelihood.
- Disclose: test temperatures unreported, 19-25 C grid assumed; AI data checkers saw test-A points before the freeze.
- Table 1 columns: series, lab/cluster, paper DOI, figure, temperature, start stage, points, role.

### 2.2 Model (Table 2 = `docs/ailsa_craig_parameter_transfer_table.md`)
- Equations restated; what was kept (activation energies, T_ref, gas seed), replaced (density), fixed from tomato
  considerations (kdiff 15 d-1 at 25 C), refitted once (Vmax, kclim_ref, Km_clim), per batch (f0), per lab (scale).
- Simulator parity-tested against an independent implementation (18 tests).

### 2.3 Fitting and development validation
- Weighted log-scale likelihood with digitisation floor; multi-start; leave-one-lab-out with everything refitted
  inside each fold.
- Cold start = start stage only (f0 from the training gap pool); warm start = first 2 points.
- Scores: shape score (centred log RMSE) for cold; log RMSE on points 3+ for warm; CRPS, peak metrics reported.
- Baselines: naive, kernel mean curve, functional mean curve, template; exploratory aligned and SITAR-type curves.

### 2.4 Pre-specified external test (pre-specified and hash-frozen before scoring (private-repository timestamp; no independent registry yet))
- Protocol frozen and hashed (b1d10027...), scoring script hashed (c82747fb...), single locked run.
- Verdict rule: direction in both clusters relative to development; why significance is impossible with 2 clusters.
- Deviations: metric mismatch found after scoring; Stage-3 gate; late data hash (all in the deviations log).

### 2.5 Post hoc analyses of test A (label every one post hoc; none re-scores the verdict)
- Decomposition by start stage; per-series temperature combinations (28,561); digitisation perturbation.

### 2.5b Exploratory development analyses
- SITAR-type baseline and its stage-rule variants (exploratory, size and shift only, chosen among variants); Sobol
  global sensitivity (v2, conditional on the fixed fit); identifiability (Jacobian spectrum, scale symmetry).

### 2.6 Software, data and AI use
- Python 3.12, NumPy, SciPy, pandas, matplotlib; repository, licence and archive DOI (to be added).
- Data statement: digitised values released with citations; publisher figure images not redistributed where not
  CC BY (`data/experimental/ailsa_craig/source_licences_README.md`).
- AI-use statement: start from section 6 of the evidence pack and rewrite it.

## 3. Results

### 3.1 Fit and parameters
- Fit quality; parameters with profile intervals and recovery bias (Table 2).
- Identifiability: The joint scale of Vmax and Km_clim is not identifiable from the data: scaling internal ethylene, Vmax and Km_clim by the same factor leaves the switch term C/(Km + C) unchanged and multiplies the efflux by that factor, which the lab scales absorb exactly (data residuals identical at x1.5 and x3); only the convention that lab log-scales sum to zero (and the gas-seed floor, inactive at the fit) fixes it. Their ratio, theta = kdiff Km/Vmax, is only weakly constrained (widest bootstrap spread, ratio 2.69) and trades off with kclim_ref and the mature-green starting states. The take-off threshold f* at 25 C is the best-constrained quantity (bootstrap 0.094-0.128, ratio 1.37).

### 3.2 Development (Figure 1 = `results/ailsa_craig_fit/lolo_dev_cold_x4.png`; Table 3)
- Cold shape score: Gwanpua 0.581, functional mean 0.534, kernel mean 0.604, aligned (Gwanpua stage rule) 0.507,
  SITAR-type no stage 0.441 (4-lab); 5-lab 0.573 / 0.465 / 0.569 / 0.536 / 0.384. The SITAR-type and aligned curves are
  exploratory, chosen among several variants (first-version aligned 0.496 / 0.490 superseded).
- Say plainly: not better than the empirical curves on development.

### 3.3 External test A (Figure 2 = `results/ailsa_craig_testA/posthoc/testA_observed_vs_predicted_x4.png`;
Figure 3 = `testA_cluster_differences.png`; Table 4 = cluster scores)
- Cold: Gwanpua lower in both clusters vs every baseline (numbers above); 5-lab fit the same direction.
- Warm: mixed vs the best warm baseline (0.949 vs 0.528; 0.749 vs 0.919); better than naive.
- Secondary series: kernel mean better (0.240 vs 0.547).

### 3.4 Why, and how robust (post hoc; Figure 4 = Sobol v2 or temperature-combination summary)
- The advantage is largest in the 3 breaker-start series (shape skill 0.63 with the 4-lab fit, 0.35 with the 5-lab fit);
  on BAR12 Gwanpua beat every registered baseline but lost to the exposed hand-set template; every cold forecast
  missed BAR12's peak height.
- Kept in every per-series temperature combination vs functional mean and naive, and in >= 99.5 % of draws at 2x the
  digitisation SD;
  vs kernel mean except WAN14 at 25 C (4-lab); warm comparisons fragile.
- Sobol: with the fit held fixed, kdiff and temperature drive the curve; Ea_clim matters little once anchored.

## 4. Discussion (about 1,000 words)

- What the result is: a pre-specified, hash-frozen direction in 2 of 2 clusters, not a significance test or a validation.
- Why the mechanism may help on breaker-start curves: it carries the rise-and-fall shape that averaging flattens;
  the development reversal and the SITAR-type result show a registered empirical curve can do the same.
- Limits: 2 clusters; assumed temperatures; borrowed activation energies; Vmax/Km not separately identifiable and
  theta weakly constrained; digitised lab means hide fruit-to-fruit variability; one cultivar; case mix differs
  (test A mostly breaker-start, development mostly mature-green), which may explain the development-to-test
  reversal; about 40 variants were tried and the QSS start and kdiff = 15 were chosen after results were seen
  (cite the selection-adjusted scores in `effect_report_*`); predictive calibration (CRPS, coverage) must be
  reported in 3.3; AI involvement and prior exposure of the data checkers; private-repository timestamp only.
- What would change the conclusion: test B (protocol drafted, not frozen: SITAR-type comparator, decision from 6
  clusters, target 8, e-value accumulation) and the student's 15/25 C experiment.

## 5. Conclusion (about 150 words)

## Declarations
- Data and code availability (repository + DOI); licence; funding (none); competing interests (none); author
  contributions (student; mentor if any); AI use (as above); acknowledgements (human reviewer).

---

## Reporting checklist map (fill the page numbers when the draft exists)

| Item (source) | Where it is answered |
|---|---|
| Context of use (Erdemir rule 1; V&V 40) | 1, 2.2; `model/ailsa_craig/README.md` |
| Independent test data, relatedness to development (TRIPOD+AI; in silico Plants; Debray 2015) | 2.1, 2.4, Table 1 |
| Per-cluster results and heterogeneity (TRIPOD-Cluster) | 3.3, Table 4, Figure 3 |
| Sample size / precision statement (Riley 2024) | 2.4, 4 |
| Calibration and shape, observed vs predicted plots (Van Calster 2016; Bennett 2013) | Figures 1-2 |
| Global sensitivity (Saltelli 2019) | 2.5, 3.4 |
| Identifiability (Raue 2009) | 3.1 |
| Uncertainty in predictions | 3.3 (CRPS, coverage in the scored outputs) |
| Code verification, competing implementation (Erdemir rule 9) | 2.2 (parity tests), 2.6 |
| Digitisation provenance and error | 2.1, 3.4 |
| Prior exposure disclosure (Weston 2019) | 2.1, 2.4 |
| Deviations table (Willroth & Atherton 2024) | Supplement S1 = deviations log |
| Open science items (TRIPOD+AI 18a-f) | Declarations |

## Supplement plan
- S1 deviations log; S2 protocol and hashes; S3 digitised data with source DOIs and licences; S4 all development
  and test-A score tables; S5 post hoc sensitivity tables; S6 code archive.
