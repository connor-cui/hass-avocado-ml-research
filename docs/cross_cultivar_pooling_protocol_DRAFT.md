# Cross-cultivar pooling protocol: DRAFT, not frozen (2026-12-08)

AI-drafted (Claude) from `research_notes/Next two tomato cultivars pipeline/research_grade_pipeline.md` ("Pooling
across cultivars legitimately afterwards"). It binds nothing until the student approves it in chat, it is copied to
`docs/cross_cultivar_pooling_protocol_FROZEN_<date>.md`, and its SHA-256 is recorded in
`docs/ailsa_craig_protocol_hashes.md`, all **before any cultivar arm scores an external test**. The cultivar arms
(Micro-Tom, Momotaro) do not write or edit this file; they only check that the frozen copy exists before scoring.
Choices marked (R) are recommendations the student may change before freezing.

## 1. Purpose

Each cultivar's external test has few independent labs (Ailsa Craig test A: 2; Micro-Tom: 2-4; Momotaro: 2 at
most), so no single cultivar can give a decisive result. Pooling answers a different, weaker question: **does the
transferred Gwanpua model package forecast cold-start curve shape better than the pre-specified empirical
comparator across tomato cultivars, on average and for a new cultivar's lab?** Each cultivar's own claim is reported
first and unchanged; the pooled claim is reported separately with its own evidence grade.

## 2. Units and inputs

- Unit: one per-lab difference d_jk = (Gwanpua lab-mean primary score) - (comparator lab-mean primary score), lab j
  in cultivar k, from each arm's frozen external test, with its standard error se_jk where the arm reports one
  (series-level spread within the lab; 0 with a single series, then the lab term absorbs it).
- Components (R): the Micro-Tom and Momotaro external tests (primary); Ailsa Craig test A as a pre-declared,
  labelled component in a sensitivity analysis only (different model version, weaker comparator: functional mean
  curve, not the SITAR-type curve); Ailsa Craig test B when scored, as a primary component.
- A lab appearing in two cultivar arms keeps both entries; the model below treats them as separate labs (recorded,
  with a sensitivity that drops the later entry).
- Cold task primary; warm task secondary with the same model.

## 3. Model and estimands

- d_jk ~ Normal(mu + u_k, tau_lab^2 + se_jk^2); u_k ~ Normal(0, tau_cult^2); mu ~ Normal(0, 0.5^2) on the score
  scale.
- Priors (R): tau_lab ~ half-normal(scale = the Ailsa Craig 4-lab development between-lab SD of d); tau_cult ~
  half-normal(scale = 0.5 x that SD); sensitivity at 0.5x, 1x and 2x both scales. With 2-4 cultivars tau_cult is set
  mostly by its prior (Friede et al. 2017), and the report says so.
- Estimands: posterior of mu (average advantage across cultivars), and the posterior predictive distribution of d
  for a new lab of a new cultivar. Report P(mu < 0) and the predictive interval; no significance claim from these.
- Check (frequentist): exact one-sided sign-flip test over all pooled labs (all 2^G sign patterns), labelled a check.
- Accumulation: the betting e-value E = product over all pooled labs of (1 + 0.5 s_j) (s_j = +1 Gwanpua better, -1
  worse, 0 tie), reported after each scored test; E >= 20 corresponds to the 0.05 level and stays valid when the
  decision to add cultivars depends on earlier results (Vovk & Wang 2021; ter Schure & Grunwald 2022).

## 4. Computation

Grid or Monte Carlo integration over (mu, tau_lab, tau_cult) in NumPy/SciPy (no install needed); a check against
R `bayesmeta` only if the student approves installing it. Code written and hashed before any arm scores; run once
after the last component included in the primary analysis is scored.

## 5. Reporting

- First, each cultivar's frozen-test result exactly as its arm reported it.
- Then a separate pooled box: number of cultivars and labs, mu with its interval, the new-lab predictive interval,
  prior sensitivity, the sign-flip check and the e-value; evidence grade "pooled, prior-dominated between cultivars"
  when there are fewer than 5 cultivars.
- A hierarchical ODE (cultivar random effects on log theta and log kclim at 25 C; f0 and lab scale per batch) may
  follow as a descriptive analysis of which kinetic terms differ by cultivar; it never re-scores any test.
