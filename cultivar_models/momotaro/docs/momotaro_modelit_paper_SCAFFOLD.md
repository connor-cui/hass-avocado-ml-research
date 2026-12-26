# Paper scaffold: Model-IT 2027 full paper for abstract D (for the student to write)

AI-prepared (Claude), 2026-12-26. **This is a scaffold, not a paper.** It fixes the structure, every number, table
and figure, and the points each section has to make, so the paper can be written in the student's own words.
Bullets are notes, not sentences to paste. Every number links to its file through `docs/momotaro_evidence_pack.md`.

- Venue: Model-IT 2027 (ISHS); abstract D was accepted as a poster on 18 Dec 2026 (as reported by the coordinating
  session). Full paper at most 8 pages, due 31 July 2027. Check the current ISHS/Acta Horticulturae author
  instructions and template before writing: section names, abstract length, reference style and figure rules there
  override this scaffold.
- Accepted title (keep it or shorten it): *What one laboratory's data can identify: profile likelihood for the
  activation energy of an avocado ethylene model transferred to tomato.*
- Wording rules that carry over from the protocol: say "single-laboratory calibration, not validation"; "hash-locked"
  (never "pre-registered"); never "validated", "digital twin", "generalises" or "confirms"; label post hoc and
  synthetic results as such.
- Rough page budget for 8 pages (an estimate; adjust to the template): abstract and keywords 0.3; introduction 0.8;
  methods 2.0; results 2.5 including 3 figures; discussion 1.2; conclusions 0.2; references 0.7.

---

## Abstract (write last; reuse the accepted abstract's facts, not necessarily its sentences)

Points, in order:
- Problem: activation energies are moved between fruits inside ripening models without checking what new data can
  identify.
- What was done: the ethylene module of Gwanpua et al. (2018) transferred to 'Momotaro' tomato; 8 published curves
  from one laboratory (154 points, 15-25 °C); hash-locked protocol; profile likelihood for Ea_clim.
- Main result: the estimate ran to the lower bound (20 kJ/mol; interval cut at 20, upper limit 24), the refit at
  59 kJ/mol failed a calibration check, and **simulated recovery failed** (a true 35 was missed in 4 of 4
  replicates), so the protocol kept the avocado value (59).
- The threshold result: once 15 °C fruit cannot cross the take-off threshold, cold data carry little information.
- Close with the calibration-not-validation sentence and the design advice (split riper lots; forecast take-off
  probabilities).
- Note for the student: the submitted abstract did not mention the failed recovery; the paper must.

## 1. Introduction

- Why ripening forecasts need temperature dependence; where activation energies come from (fitted in one fruit,
  reused in another).
- The model: Gwanpua et al. (2018) two-state ethylene module (climacteric state f, internal ethylene C; Eqs. 1, 2,
  4 and 11), with the take-off threshold f*(T) that follows from Eq. 1-2 (`docs/momotaro_threshold_derivation.md`).
- Identifiability: structural and practical non-identifiability, profile likelihood (Raue et al. 2009); estimates
  at a parameter bound (Self and Liang 1987; Andrews 2000 on why the bootstrap fails there).
- Gap (state it as what you checked, not as "first ever"): transferred kinetic parameters are rarely tested for
  identifiability in the new fruit's data.
- Question, as tested: what can one laboratory's Momotaro ethylene curves identify about Ea_clim, and what limits it?

## 2. Materials and methods

### 2.1 Data (Table 1)
- Two papers from one lab cluster: A1 = Nakamura et al. (2010), 5 single-fruit traces at 25 °C (22, 22, 21, 22, 18
  points); A3 = Suga et al. (2014), one harvest lot split across 15, 20 and 25 °C (19, 15, 15 points).
- Digitised from published figures in two independent passes; per-point digitisation SD in the likelihood
  (`data/development/final/agreement.json`).
- Inclusion rules written before any value was seen (`data/inventory/blind_series_list.csv`); weaknesses kept as
  quality labels (enclosure unstated; 2-3 fruit per point; A3 is a single lot).
- Table 1 columns: series, paper (DOI), temperature, start stage, points, role.

### 2.2 Model and parameters (Table 2 = `results/phase10/parameter_table.csv`)
- Fitted: log theta (theta = kdiff Km/Vmax at 25 °C), log kclim(25 °C), Ea_clim, one logit f0 per harvest lot, one
  lab scale, residual SD. Fixed: kdiff 15 d-1 at 25 °C, Km_clim, Ea of kdiff 19 kJ/mol, Ea of Vmax 0, phi0, density.
- Priors: theta and kclim centred on the Ailsa Craig values; Ea_clim N(59, 20^2) kJ/mol, bounds 20-150.
- Observation model: log(y + 0.1) with per-point SD sqrt(sigma^2 + sd_dig^2).

### 2.3 Protocol and decision rule
- Frozen 2026-12-10 (SHA-256 recorded) before the first fit; the fit gate opened 2026-12-13.
- E1 needs four criteria (profile interval inside the bounds and containing the mode; Laplace SD at most 10; not at
  a bound; simulated recovery); anything else is E2: refit at Ea 59, then a calibration fallback (Ea 59, theta at
  the Ailsa Craig value) if the refit fails its checks.
- Ea-prior-free 95 % profile interval: re-optimise all other parameters at fixed Ea, cut at 1.92.
- Criterion 4: 50 simulated replicates at true Ea 35, 59 and 90 from the fitted model; fail if more than 3 of the
  first 20 intervals miss the truth at any truth.

### 2.4 Within-lab checks and sensitivities
- Leave-one-temperature-out within A3 and two cross-experiment folds, scored with the shape score against a
  SITAR-type curve (Cole et al. 2010), 10 % margin, no verdict.
- Post hoc sensitivities, each logged before it ran: per-series f0, timing-plus-maturity random effects, log offset,
  Gwanpua's own initial condition, tail and detection-floor tests (left-censored likelihood after Beal 2001 and
  Ahn et al. 2008; post-climacteric production motivated by Van de Poel et al. 2012).

### 2.5 Synthetic identifiability and design
- Noise-free and noisy simulations at the development sampling plan (residual SD 0.15, prior-centre kinetics,
  f0 0.24); interval width and estimate against the true Ea; local Fisher design comparisons; new-lot forecasts
  with an assumed maturity spread (biological variation as in Hertog et al. 2004).
- Interval quality summarised with the interval score (Gneiting and Raftery 2007) where intervals are compared.

## 3. Results

### 3.1 Calibration (fig. 1; Table 2)
- Primary fit: Ea_clim 20.3 kJ/mol at the lower bound; profile interval 20 (cut) to 23.7; confirmed by re-fitting
  each Ea from 8-24 starts (upper limit 23.7; fig. 2).
- theta25 0.053 d-1 (0.025-0.090); kclim 0.688 d-1 (0.667-0.793); f0 0.100 for A3; residual SD 0.64.
- E1 fails on criteria 1 and 3. (Criterion 2 also fails as coded, but only through the Hessian's step size; say so
  and do not lean on it.)
- E2 refit at 59: lab scale at its lower bound, so it fails D1; the calibration fallback passes and is kept.
- Show honestly that the kept model fits the split lot poorly: peak days 16.1, 5.2, 2.6 at 15, 20, 25 °C against
  observed 7.0, 7.0, 6.0 (fig. 1).

### 3.2 Simulated recovery (fig. 4) — must be stated
- Criterion 4 failed: at a true 35 kJ/mol, 4 of 4 intervals missed the truth (estimates 22.4-25.6), each miss
  re-checked with more starts; at most 3 misses in 20 were allowed.
- At true 59 and 90 every interval contained the truth only because it ran to the upper bound, and the estimate was
  the prior centre (59): the data added no curvature beyond the prior.
- The study stopped at 12 of 150 replicates once the failure was fixed; the stop rule and the departure from the
  protocol's wording were logged before any external score. Report counts, not rates.

### 3.3 Why: the take-off threshold (fig. 3)
- At the fitted kinetics and maturity (f0 0.100), 15 °C fruit stop taking off above 30.0 kJ/mol and 20 °C fruit
  above 41.4; at the assumed maturity (f0 0.24) the 15 °C limit is 62.4.
- All three A3 curves peaked (days 7, 7, 6), which this model allows at the fitted maturity only for Ea below about
  30: the near-identical peak days and the threshold together push Ea to the bound (post hoc).

### 3.4 Within-lab checks (Table 3)
- Under E2: held-out 15 °C 1.08 vs 1.33 (better), 20 °C 0.84 vs 1.22 (better), 25 °C 2.06 vs 0.68 (worse);
  A3 to A1 2.31 vs 1.35 (worse); A1 to A3 1.26 vs 1.32 (no clear difference).

### 3.5 Sensitivity and misfit (Table 4; exploratory)
- Ea stays low under every variant: per-series f0 22.4; timing-plus-maturity 20.0 (profile to 28.5); log offset
  21.4 / 21.3; Gwanpua's initial condition 20.0; without the six A3 day-0/1 zeros 23.9.
- Misfit sits in the near-zero start (38.9 % of weighted SSE) and the slow tail (41.0 %); the peak carries 4.7 %.
- Tail and detection-floor tests: fill from the evidence pack when they finish.

### 3.6 Synthetic identifiability and design (one figure or a small table)
- Above the threshold, intervals widen 3.1-3.9 times (12.2 at 59 against 37-47 at 70-100) and estimates sit 2-10
  kJ/mol low.
- Colder storage leaves the expected SD unchanged at high Ea (10.02 at 90); three riper lots split across 17.5, 20,
  25 °C cut it from 10.0 to 4.5 (not halved at 59: 3.0 to 1.7).
- At 59 kJ/mol with an assumed maturity SD of 0.3 (logit), 38.6 % of simulated new lots show no 15 °C peak within
  120 days.

## 4. Discussion

- What one lab's split lot can and cannot separate (temperature against maturity and handling).
- The threshold works in both directions: too warm a design (all lots above threshold, same peak day) and too cold
  a design (lots below threshold) both starve Ea of information.
- Limits to state plainly: one lab, one split lot, digitised data, enclosure unstated, misfit in start and tail,
  external check not scored.
- What would identify Ea: riper split lots across three temperatures, replicate lots, a measured starting state.
- Practical message: forecast take-off probabilities with a peak-day distribution, not single dates.

## 5. Conclusions

- Two or three bullets the student turns into sentences; the last is "single-laboratory calibration, not
  validation".

## Figures and tables

| Item | File | Note |
|---|---|---|
| Fig. 1 | `results/phase10/fig1_fits.png` | measured points as dots, predictions as lines |
| Fig. 2 | `results/phase10/fig2_ea_profile.png` | real-data profile, multi-start |
| Fig. 3 | `results/phase10/fig3_takeoff.png` | threshold against Ea, two maturities |
| Fig. 4 | `results/phase10/fig4_recovery.png` | recovery replicates |
| Table 1 | build from the evidence pack, section 1 | data |
| Table 2 | `results/phase10/parameter_table.csv` | parameters, intervals, fixed terms |
| Table 3 | evidence pack, section 5 | within-lab checks |
| Table 4 | evidence pack, section 7 | sensitivities and misfit tests |

Eight pages will not hold all of this: choose at most four figures and three tables.

## Literature cited (each checked against Crossref on 2026-12-26; format to the ISHS style)

| Short cite | Reference | DOI |
|---|---|---|
| Ahn et al. 2008 | Ahn, J.E. et al. Likelihood based approaches to handling data below the quantification limit using NONMEM VI. J. Pharmacokinet. Pharmacodyn. 35, 401-421 | 10.1007/s10928-008-9094-4 |
| Andrews 2000 | Andrews, D.W.K. Inconsistency of the bootstrap when a parameter is on the boundary of the parameter space. Econometrica 68, 399-405 | 10.1111/1468-0262.00114 |
| Beal 2001 | Beal, S.L. Ways to fit a PK model with some data below the quantification limit. J. Pharmacokinet. Pharmacodyn. 28, 481-504 | 10.1023/A:1012299115260 |
| Cole et al. 2010 | Cole, T.J. et al. SITAR, a useful instrument for growth curve analysis. Int. J. Epidemiol. 39, 1558-1566 | 10.1093/ije/dyq115 |
| Gneiting and Raftery 2007 | Gneiting, T. and Raftery, A.E. Strictly proper scoring rules, prediction, and estimation. J. Am. Stat. Assoc. 102, 359-378 | 10.1198/016214506000001437 |
| Grimm et al. 2014 | Grimm, V. et al. Towards better modelling and decision support: documenting model development, testing, and analysis using TRACE. Ecol. Model. 280, 129-139 | 10.1016/j.ecolmodel.2014.01.018 |
| Gwanpua et al. 2018 | Gwanpua, S.G., Qian, Z. and East, A.R. Modelling ethylene regulated changes in 'Hass' avocado quality. Postharvest Biol. Technol. 136, 12-22 | 10.1016/j.postharvbio.2017.10.002 |
| Hertog et al. 2004 | Hertog, M.L.A.T.M. et al. The impact of biological variation on postharvest behaviour of tomato fruit. Postharvest Biol. Technol. 34, 271-284 | 10.1016/j.postharvbio.2004.05.014 |
| Nakamura et al. 2010 | Nakamura, N. et al. Prediction of color and firmness changes in mature green tomato (cv. Momotaro) during ripening by cumulative ethylene production. Food Preserv. Sci. 36, 67-74 | 10.5891/jafps.36.67 |
| Raue et al. 2009 | Raue, A. et al. Structural and practical identifiability analysis of partially observed dynamical models by exploiting the profile likelihood. Bioinformatics 25, 1923-1929 | 10.1093/bioinformatics/btp358 |
| Self and Liang 1987 | Self, S.G. and Liang, K.-Y. Asymptotic properties of maximum likelihood estimators and likelihood ratio tests under nonstandard conditions. J. Am. Stat. Assoc. 82, 605-610 | 10.1080/01621459.1987.10478472 |
| Suga et al. 2014 | Suga, M. et al. Changes in pericarp color, cumulative ethylene production, and quality in tomato during postharvest ripening at different storage temperatures. Food Preserv. Sci. 40, 279-283 (Crossref pages; the inventory says 279-284) | 10.5891/jafps.40.279 |
| Van de Poel et al. 2012 | Van de Poel, B. et al. Targeted systems biology profiling of tomato fruit reveals coordination of the Yang cycle and a distinct regulation of ethylene biosynthesis during postclimacteric ripening. Plant Physiol. 160, 1498-1514 | 10.1104/pp.112.206086 |

Before citing anything else, look it up the same way; never cite a source you have not opened or checked. Do not
cite the papers on the project's do-not-read list.
