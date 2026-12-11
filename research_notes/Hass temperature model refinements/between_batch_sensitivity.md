# Between-batch variation in temperature sensitivity (Q10 / Ea) and hierarchical prediction intervals for a new batch

AI-written research notes (Claude), 10 Dec 2026, for sub-question 3 of
`docs/hass_refinement_research_brief.md`. Context: 19 ripening-time ratios from 4 data sets
(`model/hass_temperature_eval/results/points.csv`); per-data-set implied Q10 (all points) Xavier 2.46, Nthai 1.90,
Erickson 1.50, Hopkirk 1.17; clean points span about 1.8-3.1; model's 90% coverage 0.90 clean, 0.53 overall.

Verification levels used below:
- **FT** = full text opened and read (PDF text extracted) this session.
- **FT-part** = full text opened, only some sections read.
- **ABS** = only an abstract/landing page opened.
- **SNIP** = seen only as a search-result snippet; NOT opened. These are listed in Gaps, not used as cited findings.

Unit conversion used throughout (my arithmetic, not from a source): for a 10-20 C interval,
Ea = ln(Q10) x R x T1 x T2 / 10 with T1 = 283.15 K, T2 = 293.15 K, so 1 unit of ln Q10 = 69.0 kJ/mol.
Q10 1.5 = 28 kJ/mol; 1.8 = 41; 2.0 = 48; 2.26 = 56; 2.46 = 62; 2.62 = 67; 3.1 = 78 kJ/mol.
Ea 59 kJ/mol = Q10 2.35; 88 = 3.6; 136 = 7.2; 163 = 10.6; 170 = 11.7; 195 = 16.8.

---

## How much do Q10/Ea of fruit ripening vary between batches/seasons in the literature?

### Takeaway
I found no published study that estimates a between-batch, between-orchard or between-season **standard deviation of
Ea or Q10** for avocado ripening or softening. The postharvest modelling school (Hertog, Tijskens, Schouten) instead
treats Ea as a fixed property of the enzyme system and puts batch variation into the *state at harvest*
(biological age, initial active-enzyme level E0, initial firmness). The best Hass evidence (24 Chilean batches,
12 orchards, 3 climatic zones, 2 harvest maturities) fitted **one common Ea set** for all batches with good fit, while
batch E0 varied about 6-fold. Across cultivars (mango Keitt vs Kent), softening Ea differs by about 25 kJ/mol.
So the project's observed spread in *apparent* Q10 (about 1.8-3.1 on clean points) is plausibly explained partly by
batch maturity/storage state interacting with fixed multi-step Ea, and partly by protocol and data artefacts.

### Cited findings
**Avocado (Hass)**
- Hernández et al. (preprint, CI2MA 2020-30) sampled 'Hass' from 12 orchards in 3 agro-climatic zones of Chile
  (coast, intermediate, interior) at early (>23-26% DM) and middle (>26-<30% DM) harvest = 24 batches, 4200 fruit;
  fruit stored 30 d at 5 C in regular air or CA (4 kPa O2, 6 kPa CO2), then shelf life at 20 C to ready-to-eat
  (4-8 N). — [Hernández, Uarrota, Paredes, Fuentealba, Defilippi, Campos-Vargas, Meneses, Hertog, Pedreschi, preprint 2020-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf) (FT)
- Model: Hertog-type autocatalytic enzyme softening model, Tref = 288.15 K, both rate constants Arrhenius with their own
  Ea. "Assuming the kinetic parameters are fixed properties of the enzymatic systems involved, these parameters were
  kept in common for all batches." Only E0 (initial active enzyme, % of pool = a maturity/biological-age measure) and
  F0 (initial firmness) were batch- then fruit-specific. — [same preprint](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf) (FT)
- Common estimates across all 24 batches (Table 2): softening Ea_kf = 1.63e5 J/mol (s.e. 1962), enzyme-activation
  Ea_ke = 87,916 J/mol (s.e. 4898); kf,ref = 0.0089 /d; ke,AIR,ref = 0.0019 /d; ke,CA,ref ~ 0 (not different from zero);
  Ffix 11.8 N. Batch-average E0 ranged 3.4-19.3% (batch 1 fixed at 6.35%); batch F0 86-118 N; R2adj 87.6% at batch
  level; fruit-level E0 spanned 0-100%. — [same preprint](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf) (FT)
- Middle-harvest fruit had higher average E0 than early harvest (one interior orchard reversed); E0 distributions
  were similar across zones except one interior orchard; the authors state the model "can be utilized to predict the
  batch specific ripening behaviour ... given the distribution of E0 is known." — [same preprint](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf) (FT)
- Caveat on identifiability of Ea in that study: only two temperatures were used (5 C storage, 20 C shelf), and
  storage atmosphere changed ke at the same time. — [same preprint](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf) (FT; caveat is my reading of the design)

**Other fruit**
- Mango (Schouten et al. 2018, Front. Plant Sci. 9:1647, DOI 10.3389/fpls.2018.01647): Ea of the softening-enzyme
  rate fitted per cultivar, Tref 22 C: Keitt 169.9 (SD 3.6) kJ/mol, Kent 194.5 (SD 17.6) kJ/mol; enzyme-degradation Ea
  Keitt ~0 (SD 8.2), Kent 162.2 (SD 20.3). Ea was **not** estimated per batch; batch differences (sourcing areas,
  years) went into final firmness and an ethylene factor per batch, initial firmness per fruit. — [Schouten et al. 2018](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full) (FT, via fetch summary)
- Gwanpua et al. (2018) model Ea values used in this project (19, 59, 136, 275 kJ/mol for diffusion, climacteric switch,
  softening, colour) — from the project brief, `docs/hass_refinement_research_brief.md` (local, FT).

### Inferences
- **Fixed Ea can still produce a batch-varying apparent Q10.** In multi-step models the ripening-time ratio depends on
  which step limits the timeline. With Hernández's Ea of 88 kJ/mol (Q10 ~3.6) for activation and 163 kJ/mol
  (Q10 ~10.6) for softening, a batch that starts with more active enzyme (higher E0, more mature) spends relatively
  more time in the softening step and would show a different apparent whole-fruit Q10 than an immature batch. The
  Gwanpua model has the same multi-step structure (59 vs 136 kJ/mol). So a between-batch term could be put either on
  a global sensitivity multiplier s_j (the brief's proposal) or, more mechanistically, on the initial state
  (maturity/E0/biological age). The second is the convention in the postharvest literature above.
- The observed spread of per-data-set implied Q10 (all 19 points) is SD(ln Q10) = 0.32, i.e. about 22 kJ/mol in Ea,
  a factor of about 1.37 on Q10 (my calculation from `points.csv` values in EVALUATION.md). As a multiplier of the
  mechanism's implied Q10 (2.26), s_j = ln Q10_j / ln 2.26 = 1.10 (Xavier), 0.79 (Nthai), 0.50 (Erickson),
  0.19 (Hopkirk); SD 0.39. But Hopkirk's 1.17 is driven by the 30 C abnormal point and Erickson's by the 21-27 C
  artefact. Clean points (1.8-3.1) correspond to s in roughly 0.72-1.39, Ea about 41-78 kJ/mol.
- The between-cultivar Ea difference for mango softening (Kent minus Keitt, about 25 kJ/mol, i.e. about 0.36 in
  ln Q10 for 10-20 C; per-step Q10 11.7 vs 16.8) is similar in kJ/mol to the project's between-data-set spread
  (SD about 22 kJ/mol). Between-batch variation within one cultivar is plausibly smaller than a cultivar difference,
  which argues for a tau prior that allows, but does not centre on, the full all-points spread.

### Gaps
- No avocado (or other fruit) paper found that reports a **between-season or between-orchard SD of Ea/Q10**. Searches on
  avocado, kiwifruit, apple, pear and tomato returned only maturity-driven rate differences, not Ea differences.
- Hernández et al.: published journal version and DOI not verified (only the 2020 CI2MA preprint opened).
- Not opened (SNIP only): Schouten truss-tomato colour/firmness model reporting a grower-dependent but not
  season-dependent maturity relation ([WUR record](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/));
  Hertog et al. 2016 kiwifruit softening with harvest-linked enzyme pool (97% variance explained); apple Cripps Pink
  Arrhenius softening model tested across regions/seasons (Massey thesis); Royal Gala two-season softening driven by
  maturity. These suggest the same pattern (variation in rates via maturity, not Ea) but are unverified.
- Older avocado Q10 literature (Erickson & Kikuta 1964, Hopkirk 1994, Eaks 1983, Zauberman) is already in the project;
  I found no meta-analysis of avocado ripening Q10.

---

## Best-practice Bayesian/hierarchical kinetics in food science for prediction to new conditions

### Takeaway
van Boekel's workflow (J. Food Eng. 2021) is the main food-science template: fit untransformed data globally (not the
two-step "fit k per temperature, then regress ln k on 1/T"), reparameterise Arrhenius around a reference temperature
to kill parameter correlation, use weakly informative priors from kinetic expert knowledge (half-Cauchy for SDs), do
prior- and posterior-predictive checks, and use multilevel (partial pooling) for parameters that vary between groups.
The between-group SD it estimates is "real variation", distinct from the SE of a parameter. Predictive capacity, not
fit, is the stated main evaluation goal. For the project this maps directly to: global log-ratio likelihood, Tref
centred, group-level random effect with an informative hyperprior, prediction for a new group from the population
distribution.

### Cited findings
- van Boekel, M.A.J.S. (2021) "Kinetics of heat-induced changes in foods: A workflow proposal", J. Food Eng. 306:110634,
  DOI 10.1016/j.jfoodeng.2021.110634 (open access). Workflow: (i) order per temperature, (ii) global analysis of all data
  for Arrhenius parameters with a possibly varying order via multilevel modelling, (iii) evaluate fit "and, even more
  importantly, predictive capacity". — [van Boekel 2021](https://edepot.wur.nl/546115) (FT)
- Reparameterisation: k = k_ref exp((Ea/(R Tref))(1 - Tref/T)); "reparameterization and rescaling is necessary to avoid
  strong parameter correlation and numerical difficulties during nonlinear regression." — [van Boekel 2021](https://edepot.wur.nl/546115) (FT)
- Priors used in the multilevel model (Eq. 10): c0 ~ N(66,10); k_ref ~ N(0.1,1); Ea/(R Tref) ~ N(25,10);
  n_t ~ N(1, sigma_nt); sigma_nt ~ half-Cauchy(10); sigma_e ~ half-Cauchy(25); fitted in Stan via brms/rstan 2.21.2;
  prior predictive checks, MCMC checks (R-hat, traces), posterior predictive checks. Priors "reflect expectations of the
  researcher before analyzing the data, they do not reflect variation in the real world." — [van Boekel 2021](https://edepot.wur.nl/546115) (FT)
- Concepts: no pooling vs complete pooling vs partial pooling; multilevel modelling "allows a better characterization
  of variability as it splits up variance over levels", "compensates for possible correlations between measurements",
  and "learns from other related regressions"; the paper notes correlation within experiments "is an underestimated
  problem in kinetics"; multilevel modelling is "not much applied in kinetics", with examples cited in food
  microbiology/risk assessment (Garre et al. 2020; Juneja et al.) and meta-analysis (Jaloustre et al. 2012). SE of a
  parameter expresses estimation uncertainty, while sigma_e and sigma_nt "are a measure for the real variation". —
  [van Boekel 2021](https://edepot.wur.nl/546115) (FT)
- In van Boekel's carnitin case study the reaction order varied 0.9-1.6 across temperatures; sigma_nt was estimated
  "rather small (but note that its SE is quite high)" — i.e. a between-group SD estimated from a handful of groups is
  very uncertain. — [van Boekel 2021](https://edepot.wur.nl/546115) (FT)
- Postharvest precedent for batch-level prediction: Hertog-type models keep Ea common and estimate a batch distribution of
  the harvest-state parameter, then predict a new batch by Monte Carlo from that distribution (Hernández et al. used
  4200 fruit-level (E0,F0) pairs, one random parameter set per region, for logistics-chain simulations). —
  [Hernández et al. preprint](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf) (FT)

### Inferences
- The project's current intervals are "parameter SE" intervals in van Boekel's terms; what is missing is the
  between-group "real variation" level. A two-level model (points within data sets) is the textbook fix.
- van Boekel's multilevel model varies the reaction order across *temperatures*; the project needs variation across
  *data sets* in temperature sensitivity, which is the same machinery with a different grouping factor.
- Predicting a NEW group means drawing the group effect from N(s0, tau^2) with posterior uncertainty in s0 and tau,
  not using any fitted group's effect. This is the "new level" prediction in brms (`allow_new_levels = TRUE`,
  `sample_new_levels = "gaussian"`); I did not open the brms documentation this session, so treat the argument names as
  unverified.

### Gaps
- Not opened (SNIP only; HAL returned a bot-check page): Roux & van Boekel (2022), "Multilevel modeling in food science:
  A case study on heat-induced ascorbic acid degradation kinetics", Food Research International (HAL hal-03820064). It
  is the closest food-science example of group-varying kinetic parameters, worth reading for priors on between-group SD.
- Not opened: van Boekel (2020) Trends Food Sci Technol tutorial on Bayesian kinetics; van Boekel 2025 multiresponse
  Stan paper (edepot.wur.nl/684506); van Boekel's book "Kinetic Modeling of Reactions in Foods" (2009).
- I found no food-science paper that does leave-one-group-out validation of a new-batch prediction interval for an
  Arrhenius parameter.

---

## With only 4 groups, how to set or estimate tau and avoid overconfidence? Prediction intervals for a new batch and LOGO validation

### Takeaway
With 3 training groups per leave-one-out fold, tau cannot be estimated from data: frequentist/empirical-Bayes
estimates (DerSimonian-Laird, REML) often hit zero, and the honest frequentist prediction interval needs a t quantile
with k-2 = 1 degree of freedom (90% two-sided multiplier 6.31), which is useless. The meta-analysis literature's
answer for very few studies is a **weakly informative prior on tau**, chosen by checking the implied prior predictive
spread of a new group's effect; Röver et al. (2021) show how, and for a 4-study example recommend a half-normal prior
whose 95% quantile sits at the upper end of plausible heterogeneity. Set the tau prior *before* scoring (pre-register),
centre s0 on the mechanism (s0 ~ N(1, small)), integrate tau out (do not plug in a point estimate), score per point
and per held-out group, and report prior sensitivity.

### Cited findings
- Röver C, Bender R, Dias S, Schmid CH, Schmidli H, Sturtz S, Weber S, Friede T (2021) "On weakly informative prior
  distributions for the heterogeneity parameter in Bayesian random-effects meta-analysis", Res. Synth. Methods
  12(4):448-474, DOI 10.1002/jrsm.1475; arXiv 2007.08352. Weakly informative priors for tau are suggested "particularly
  with (very) few studies"; no consensus exists on a general specification. — [Röver et al. 2021, arXiv](https://arxiv.org/abs/2007.08352v3) (FT-part; PDF text extracted)
- Their method: judge a tau prior by its **marginal prior predictive** for a new study's effect, theta_i - mu, obtained by
  sampling tau from the prior then theta_i given tau. Table 3 (half-normal priors): HN(0.1) gives tau median 0.07, 95%
  quantile 0.20, 95% predictive theta-mu [-0.22, 0.22]; HN(0.2): 0.13, 0.39, [-0.44, 0.44]; HN(0.5): 0.34, 0.98,
  [-1.09, 1.09]; HN(1.0): 0.67, 1.96, [-2.18, 2.18]. Rescaling the prior rescales these proportionally. Dias et al.
  (2013) chose HN(0.32) for a log odds ratio from an implied predictive range for exp(theta - mu) of [0.5, 2.0]. —
  [Röver et al. 2021](https://arxiv.org/pdf/2007.08352v2) (FT-part)
- Table 4: priors matched to a common median of 1: half-normal(1.48) 95% quantile 2.91; half-Student-t4(1.35) 3.75;
  half-Cauchy(1.00) 12.7 (predictive interval [-10.1, 10.1]); exponential 4.32. A half-Cauchy needs a scale about 2/3 of
  a half-normal's for the same median; the ratio of 95% quantile to median indicates tail heaviness. — [Röver et al. 2021](https://arxiv.org/pdf/2007.08352v2) (FT-part)
- The unit information standard deviation (UISD, the SD of a single observation's contribution) is a "landmark" for the
  heterogeneity scale; priors can be defined relative to it. Guiding questions include: what between-study differences
  are plausible; is external empirical heterogeneity information available; can the prior information pin down prior
  quantiles of tau or prior-predictive quantiles of theta_i. — [Röver et al. 2021](https://arxiv.org/pdf/2007.08352v2) (FT-part)
- In their worked example with **four studies**, they suggest HN(0.5) (P(tau <= 1) ~ 95%) as a slightly conservative
  choice; larger tau "imply wider prediction intervals and less shrinkage". — [Röver et al. 2021](https://arxiv.org/pdf/2007.08352v2) (FT-part)
- van Boekel uses half-Cauchy hyperpriors for the between-group SD and checks them by prior predictive simulation. —
  [van Boekel 2021](https://edepot.wur.nl/546115) (FT)

### Inferences (design for this project)
**Model (the brief's form).** For data set j and point i:
ln r_ij = s_j * g_ij + e_ij, where g_ij = the frozen mechanism's predicted log ratio for that point (including any cold
hold, so g already contains storage history), e_ij ~ N(0, sigma^2 + m_ij^2) with m_ij an optional known
digitisation/measurement SD, s_j ~ N(s0, tau^2), s0 ~ N(1, sd_s0^2) (centred on "mechanism right"). Then
s_j = 1 means the data set has exactly the mechanism's sensitivity; s_j = 0.8 means its ln Q10 is 80% of the model's.
Because g already encodes temperature, the ratio form also handles Tref_j differences automatically.

**Prior choice, made before scoring.**
- sd_s0: about 0.1-0.15. The mechanism is calibrated on one batch and ties the Xavier Arrhenius fit; it should not
  be allowed to drift far on 3 groups.
- tau: half-normal with scale 0.25 as primary (median 0.17, 95% quantile 0.49; the prior predictive for a new data
  set's s then spans roughly 1 +/- 0.5, i.e. Q10 from about 1.5 to 3.4 around 2.26, which brackets the clean-point
  range 1.8-3.1 with some room). Sensitivity runs: HN(0.15), HN(0.5), half-t4(0.2). Do the prior-predictive check
  Röver-style: sample tau, then s_new, and convert to implied Q10 and Ea before any LOGO scoring.
- Empirical information for tau: the clean-point implied Q10 range gives s about 0.72-1.39 (my calculation); the
  all-points per-set SD of s is 0.39 but is inflated by heat and artefact points. Do not set the prior from the
  held-out fold's own data; if you calibrate the prior on all 4 sets, say so and treat LOGO as optimistic.
- sigma (within-set residual): half-normal(0.1) on the log scale (clean MAE is about 0.10).

**Why not plug-in empirical Bayes.** With 3 groups, a REML/DL tau-hat is often 0 and the plug-in predictive then
equals the current (overconfident) interval. The frequentist HTS interval uses t with k-2 df: 90% multipliers 6.31
(k = 3), 2.92 (k = 4), 2.35 (k = 5) (standard t-table values). Full Bayes with an informative tau prior is the only
practical route; integrate tau out.

**Which points enter tau.** A random slope cannot represent missing heat suppression; including >=30 C points would
inflate tau and widen every interval. Fit tau on clean points (primary), with "all points" as a sensitivity analysis.
Report the Nthai late batch separately. The Xavier set is the mechanism's own calibration-adjacent harvest, so its s is
not an independent draw; consider a sensitivity run without it.

**LOGO with 4 groups.**
- Fold k: fit (s0, tau, sigma) on 3 data sets, predict all points of the held-out set from
  s_new ~ N(s0, tau^2) integrated over the posterior. Never use the held-out set's s_j.
- Points within a held-out set share one s_new, so their errors are correlated. Report per-point metrics (coverage,
  interval score, CRPS) **and** per-group joint metrics (joint log predictive density of the held-out vector; whether all
  its points fall inside). Effective sample size for coverage is closer to 4 than to 19, so 4-fold coverage can only be
  judged coarsely; say so.
- Baselines in the same folds: (A) current frozen factor with parameter-only intervals; (B) complete pooling (one s, no
  tau); (C) hierarchical. Paired per-point interval-score differences with a group-level bootstrap/permutation.
- Expected behaviour: (C) should widen intervals mainly where g is large (cold side, long holds) because the random
  effect multiplies g; at T = Tref intervals stay narrow. This is a feature: it matches the multiplicative nature of
  sensitivity variation.

**Scores (definitions as already used in EVALUATION.md).** Central (1-a) interval [l,u]:
IS_a = (u - l) + (2/a)(l - y)1{y < l} + (2/a)(y - u)1{y > u}. Sample CRPS: mean|X - y| - 0.5 mean|X - X'|. PIT = share of
predictive draws below y.

**Python recipe (numpy only, exact marginalisation on a grid; no MCMC needed for this linear-in-s model).**

```python
import numpy as np

def _logmvn(y, mean, C):
    L = np.linalg.cholesky(C)
    z = np.linalg.solve(L, y - mean)
    return -0.5 * z @ z - np.log(np.diag(L)).sum() - 0.5 * len(y) * np.log(2 * np.pi)

def fit_grid(y, g, grp, m_meas=None, m0=1.0, sd0=0.12, tau_scale=0.25, sig_scale=0.10,
             tau_grid=np.linspace(1e-4, 1.2, 160), sig_grid=np.linspace(0.01, 0.5, 120)):
    """y = ln(observed ratio), g = mechanism ln(ratio), grp = data-set labels (training sets only)."""
    y, g = np.asarray(y, float), np.asarray(g, float)
    n = len(y); m_meas = np.zeros(n) if m_meas is None else np.asarray(m_meas, float)
    same = (np.asarray(grp)[:, None] == np.asarray(grp)[None, :]).astype(float)
    GG = np.outer(g, g)
    out = []
    for tau in tau_grid:
        for sig in sig_grid:
            # y ~ N(m0*g, sd0^2 g g' + tau^2 (g g' within group) + diag(sig^2 + m^2))
            C = sd0**2 * GG + tau**2 * GG * same + np.diag(sig**2 + m_meas**2)
            ll = _logmvn(y, m0 * g, C)
            lp = -0.5 * (tau / tau_scale)**2 - 0.5 * (sig / sig_scale)**2   # half-normal priors
            # conjugate posterior of s0 given (tau, sig): Gaussian
            Cs = tau**2 * GG * same + np.diag(sig**2 + m_meas**2)
            Ci = np.linalg.inv(Cs)
            P = 1 / sd0**2 + g @ Ci @ g
            mu = (m0 / sd0**2 + g @ Ci @ y) / P
            out.append((tau, sig, ll + lp, mu, 1 / P))
    a = np.array(out)
    w = np.exp(a[:, 2] - a[:, 2].max()); w /= w.sum()
    return dict(tau=a[:, 0], sig=a[:, 1], w=w, mu_s0=a[:, 3], var_s0=a[:, 4])

def predict_new_group(fit, g_new, m_new=None, ndraw=20000, rng=np.random.default_rng(1)):
    g_new = np.asarray(g_new, float); m_new = np.zeros_like(g_new) if m_new is None else np.asarray(m_new)
    k = rng.choice(len(fit["w"]), size=ndraw, p=fit["w"])
    s_new = rng.normal(fit["mu_s0"][k], np.sqrt(fit["var_s0"][k] + fit["tau"][k]**2))  # ONE draw per group
    e = rng.normal(0, 1, (ndraw, len(g_new))) * np.sqrt(fit["sig"][k][:, None]**2 + m_new**2)
    return s_new[:, None] * g_new[None, :] + e            # draws of ln ratio, shape (ndraw, n_new)

def scores(draws, y, alpha=0.10):
    lo, hi = np.quantile(draws, [alpha / 2, 1 - alpha / 2], axis=0)
    cover = (y >= lo) & (y <= hi)
    IS = (hi - lo) + 2 / alpha * (lo - y) * (y < lo) + 2 / alpha * (y - hi) * (y > hi)
    crps = np.abs(draws - y).mean(0) - 0.5 * np.abs(draws[::2] - draws[1::2]).mean(0)
    pit = (draws < y).mean(0)
    return dict(cover=cover, IS=IS, crps=crps, pit=pit, width=hi - lo)

def logo(df, **prior):
    """df columns: dataset, y (= ln obs_ratio), g (= ln factor), optional m (meas SD). Clean subset recommended."""
    res = {}
    for held in df.dataset.unique():
        tr, te = df[df.dataset != held], df[df.dataset == held]
        fit = fit_grid(tr.y, tr.g, tr.dataset, **prior)
        d = predict_new_group(fit, te.g)
        res[held] = scores(d, te.y.values) | {"post_tau_mean": (fit["w"] * fit["tau"]).sum()}
    return res
```
Notes on the recipe: (1) the marginal covariance integrates out every s_j and s0 analytically, so the only numerical
integration is the 2-D (tau, sigma) grid, which is exact enough and cannot "fail to converge" (the project's earlier
hierarchical ethylene model was unconverged). (2) Use `y = ln(obs_ratio)` and `g = ln(factor)` from `points.csv`;
if the mechanism's own parameter uncertainty should also enter, replace g by its Monte Carlo draws (q05/q95 are
available) and average the predictive over them. (3) Run the same `logo()` for prior sensitivity (tau_scale 0.15, 0.25,
0.5) and for clean vs all points; pre-register the primary choice.

**NumPyro equivalent (if a sampler is preferred; non-centred to avoid funnels with 3 groups):**
```python
import numpyro, numpyro.distributions as dist, jax.numpy as jnp
def model(g, gid, J, y=None):
    s0 = numpyro.sample("s0", dist.Normal(1.0, 0.12))
    tau = numpyro.sample("tau", dist.HalfNormal(0.25))
    sig = numpyro.sample("sig", dist.HalfNormal(0.10))
    with numpyro.plate("sets", J):
        z = numpyro.sample("z", dist.Normal(0, 1))
    s = s0 + tau * z
    numpyro.sample("y", dist.Normal(s[gid] * g, sig), obs=y)
# new group: s_new = s0 + tau * Normal(0,1) per posterior draw; y_new = s_new * g_new + sig * Normal(0,1)
```
Use NUTS with target_accept_prob about 0.95 and check divergences; with 3 groups the tau posterior will largely echo
its prior, which is expected and should be reported.

**Alternative structure consistent with the postharvest literature.** Instead of (or alongside) a random multiplier on
g, put the random effect on the initial maturity/biological-age state of the ODE (the E0 analogue), keeping Ea fixed.
This can be evaluated with the same LOGO scores, but needs ODE runs per draw; the s_j model is the cheap first step.

### Gaps
- Not opened (SNIP only; PMC returned a bot-check page): Partlett & Riley (2017) Stat. Med., DOI 10.1002/sim.7140,
  simulation of coverage of REML-based 95% prediction intervals; snippets say researchers "should be wary" of
  frequentist random-effects prediction intervals with few studies. Also Nagashima, Noma & Furukawa (2019) bootstrap
  prediction intervals (arXiv 1804.01054) and Kronthaler & Held (arXiv 2510.13216). The exact coverage numbers are not
  verified here.
- Not opened: Gelman (2006) on priors for hierarchical variance parameters; Gneiting & Raftery (2007) on proper scoring
  rules (interval score, CRPS). The formulas above are standard definitions already in the project's evaluation, not
  quoted from those papers this session.
- No source found that validates hierarchical temperature-sensitivity intervals leave-one-group-out with as few as 4
  groups in postharvest or food kinetics; the LOGO design above is my recommendation, not a published protocol.
- Side observation (local file): `model/hass_temperature_eval/EVALUATION.md` ends with stray shell lines ("EOF" and a
  `hass_commit.sh` command), apparently a heredoc artefact; worth removing.
