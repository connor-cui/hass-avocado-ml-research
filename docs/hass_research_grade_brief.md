# Brief for deep research pass 3: is the project research-grade, and what would make it so?

AI-written (Claude), 7 Dec 2026, using the instant-prompt skill. It is built from the user's request:

> do deep resarch on whehter or not this is reaserch grade and if not, how can we get it to reaserch grade ... consdier if you've used exsiting methods and accounted for future works

It goes to the deep-research skill unchanged.

**Builds on:**
- `reports/Hass ML methods audit.md` (pass 1)
- `reports/Hass ML new method combinations.md` (pass 2)
- `reports/Research-standard checklist (2026-12-01).md`

## Question

Is the Hass avocado / Ailsa Craig tomato direct-ML project research-grade? "Research-grade" means it would survive peer review at a postharvest or computational-biology journal as an honest exploratory study.

**If it is not, what concrete changes would get it there?**
- Look at both the methods (process) and the evidence (data and claims).
- Has the project used the established existing methods where they exist, rather than home-made substitutes?
- Has it accounted for the future-work directions the literature names?

## What the project is and has done (read before searching; do not re-propose finished items)

Sources: `reports/SUMMARY.md`, `model/hass_direct_ml/README.md`, `docs/hass_direct_ml_STATUS.md`.

**The model.** Gwanpua, Qian & East (2018), an 8-state Hass ethylene/ripening ODE. Inferred θ = log Vmax, log kdiff_ref, log kclim_ref, logit fclim0. The data are 10 barrels from one study at three temperatures, plus Eaks 1978/1983 (digitised) as out-of-study data.

**Process already in place:**
- Hashed preregistrations before scoring, with kill criteria.
- Deviations and amendments logged, never backdated.
- Two independent AI critiques per study, plus errata.
- AI-written code is labelled.
- Results are reported whatever they are.

**Studies:**

| Study | Method | Outcome |
|---|---|---|
| 1 | UDE (neural softening rate) | Non-inferior to a GP; failed on an unseen treatment; symbolic law not identifiable |
| 2 | Gaussian NPE | Failed |
| 2b | Bounded mixture NPE | Met (SBC and coverage on simulations, within 0.25 of MCMC on 2 barrels) |
| 2c | Design-conditioned NPE, frozen and applied to Eaks 1983 | Not met (off by about 1.3 on log kdiff_ref) |
| 3 | Emulator + hierarchical Bayes | Not met; sampler never converged; measured-outlet leak |

**Post-hoc work:**
- **P0 scorecard.** Interval score, CRPS, LOGO conformal.
- **P1 and P1b.** Misspecification detectors on digitised Eaks 1978; the network scores are at chance after a day-0 artefact was removed.
- **Study 3i.** Leak-free forecasts.
- **Study 3m.** Eq. 14 barrel mass balance; mechanistic forecasters reach parity with a conformal GP: 4.55 vs 4.36 on the 90% interval score, no difference shown.
- **Study 3b.** Consistent emulator plus a hand-written adaptive HMC. FAILED its sampler validation: 1 of 20 converged, with 18 needed. Two reviews found no bug; the trajectory cap and separated chains are blamed.
- **Study 3c (drafted, not hashed).** A hand-written Stan-style multinomial NUTS with a dense metric, a dev phase choosing among 4 preset configurations on synthetic data, then the same validation gate. A smoke test shows tree depth 10 (1,023 steps, about 7 s per iteration) throughout early warm-up. See `model/hass_direct_ml/protocol_study3c.json` and `study3c.py`.

**Tomato.** A structure transfer to Ailsa Craig tomato: multi-lab digitised data, leave-one-lab-out testing, synthetic recovery checks. It lives on branch `ailsa-craig-tomato`.

## Sub-questions (one researcher each)

1. **Standards and reporting.**
   - Which published standards define "research-grade" for this kind of work, and where does the project fall short of each?
   - Standards to check: REFORMS (ML-based science), TRIPOD+AI, Bayesian workflow (Gelman et al. 2020), BARG (Kruschke 2021), preregistration of secondary data analysis (data already seen), Registered Reports, NeurIPS/ICML reproducibility checklists, and journal policies on AI-written code and text.
   - Cover multiplicity and forking paths across about 15 studies: is a "post hoc on known data" label enough?
   - Give a per-standard gap list for this project, with each gap marked fixable or not fixable without new data.
2. **Bayesian computation: established tools vs the home-made samplers.**
   - Is a self-written HMC or NUTS acceptable in peer review? What validation would reviewers demand (SBC per Talts 2018 and Modrák 2023, posteriordb reference posteriors, E-BFMI, tree-depth saturation)?
   - Can Stan (CmdStanPy, with Stan's own ODE solvers and no emulator), NumPyro/JAX, PyMC or BlackJAX run on CPU-only Windows? What are the install steps and toolchain, and what runtime would a 4-parameter, 8-state ODE hierarchical model with 9 groups take?
   - How should emulator error enter the likelihood (Kennedy–O'Hagan, inflating the noise by the emulator's error)?
   - When chains separate and NUTS saturates its tree depth, which diagnosis comes first: structural or practical identifiability (profile likelihood, Raue 2009; DAISY / StructuralIdentifiability), prior predictive checks, or reparameterisation (centred, non-centred, partial)? Pathfinder or multi-path initialisation? Is it legitimate to choose a sampler configuration on dev synthetic data?
   - Give a concrete recommendation for Study 3c: proceed as drafted, switch tools, drop the emulator, or check identifiability first. Include the cost of each.
3. **Evaluation and inference with very few groups.**
   - Are the scoring and testing choices standard and adequate with 10 barrels?
   - Topics: proper scoring rules (Gneiting & Raftery 2007; interval score, CRPS, log score); LOGO-CV vs PSIS-LOO for grouped data; finite-sample conformal guarantees and coverage variability at n = 9–10 (jackknife+, CV+); paired comparisons with 10 clusters (t-interval vs permutation vs bootstrap); equivalence or non-inferiority (TOST) so that "no difference shown" carries information; power and minimum detectable effect; correction across studies; whether the baselines (conformal GP, shared refit, published parameters) are the hardest reasonable ones.
4. **Existing methods and future-work coverage.**
   - For simulation-based inference (sbi package, BayesFlow, SBC, misspecification-robust SBI such as RNPE and learned discrepancy), SciML/UDE (identifiability-constrained UDE, E-SINDy) and postharvest digital twins (for example Defraeye 2021):
     - which established methods has the project used, substituted with home-made code, or skipped?
     - which future-work and open-problem items from those papers remain unaddressed?
   - Build a table with one row per method or future-work item, giving its status (done, partly done, home-made substitute, missing) and the evidence: a file, or a citation with DOI.
   - Do not repeat the passes 1–2 proposals unless their status changed.
5. **Data, external validity and what can be claimed.**
   - With published data only (the student cannot collect fruit), what is the strongest evidence achievable for Hass and for the tomato transfer?
   - Topics: digitisation-error standards (WebPlotDigitizer accuracy, double digitisation); additional public or digitisable Hass and tomato ethylene datasets not yet used; how to phrase exploratory vs confirmatory claims; what postharvest journals (Postharvest Biology and Technology, Computers and Electronics in Agriculture, Food Research International) and student venues expect for such a study.
   - Say what cannot be fixed without new experiments.

## Constraints (hard)

- **Compute.** The student's Windows 11 laptop: 14 CPU cores, no GPU, Python 3.11/3.12, PyTorch 2.x. No packages are installed without asking the student, so recommendations must list install steps and risks, with a PyTorch fallback.
- **Data.** Published data only. Real measurements anchor every claim.
- **Rigor rules:**
  - Never refit on generated trajectories as if they were measurements.
  - Calibration is not validation.
  - Do not invent fruit-level Km values.
  - Every new study needs a hashed protocol with kill criteria before scoring, fold-honest evaluation and the hardest baseline.
  - Earlier verdicts (Study 2c, Study 3b) stay as reported.
- **Citations.** Cite only sources actually opened, with DOI or arXiv ID and verification level. No invented citations. Literature up to December 2026. "Not found" claims list the searches used.

## What a good answer contains

1. **A verdict on each dimension** (process, computation, evaluation, methods coverage, evidence/claims): research-grade, partly, or not, with evidence for each.
2. **A ranked gap list.** Each gap gives:
   - severity (blocks peer review / weakens it / cosmetic);
   - the concrete fix;
   - which study or file it affects;
   - cost on this laptop;
   - whether it needs new data.
3. **Two tables:** existing methods (used / home-made / missing) and literature future-work items (addressed / partly / not).
4. **A specific recommendation for Study 3c** before its protocol is hashed.
5. **A short "minimum path to research-grade":** the smallest set of changes that would make the current claims defensible, kept separate from nice-to-haves.
