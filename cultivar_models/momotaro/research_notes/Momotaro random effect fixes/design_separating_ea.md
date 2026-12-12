# Experimental designs that separate Arrhenius Ea from between-lot timing differences (ethylene climacteric)

AI-written (Claude), 2026-12-11. STATUS: complete (one research pass, about 30 tool calls).
Scope: lot-vs-temperature separation only. General design findings for the Momotaro development set are in
`../Ethylene model identifiability methods/project_design_findings.md` and are not repeated here.
Sealed sources (Nguyen/Nakano/Maezawa 2006; Win Win Myint/Motonaga 2001) were not read or cited; Acta Hortic
1311_11 and Sci. Rep. 2022 PMC9114344 were not opened.
Reading depth: van Boekel 2021 and the Hernandez/Hertog avocado preprint were read in full text (PDF extracted);
Hertog 2007 abstract read; the arXiv 2025 design paper read in HTML. Everything else comes from abstracts or
search-engine snippets of abstracts and is flagged as such where it matters.

## Optimal design for Arrhenius / kinetic parameter estimation (temperatures, replicates, dynamic designs)

### Takeaway
For the Arrhenius slope, the optimal-design literature consistently puts experiments at the extremes of the
usable temperature range (two-point designs in 1/T are D-optimal for a single isothermal rate), and a design aimed
at one parameter (c-optimal for Ea) can differ sharply from a D-optimal design. When lot effects exist, the number
of independent lots at different temperatures, not the number of measurements per lot, sets the Ea floor;
van Boekel's rule of thumb is 5-6 group levels, and 3-4 temperature datasets give limited degrees of freedom
"whatever method is used".

### Cited Findings
- Isothermal designs: Ea and the pre-exponential factor are best estimated with experiments at the two extreme
  temperatures of the tested range; deviations between guessed and true parameter values did not seriously
  compromise the design (Brandao, Oliveira & Cunha 2001, abstract via search snippet) —
  [AGRIS record](https://agris.fao.org/search/en/records/65de248d4c5aef494fda478a)
- For an Arrhenius model with uncorrelated errors, a two-point design is optimal among approximate designs
  (search snippet; full text not checked) — [Stokes, Mandal & Wong 2020, differential-evolution D-optimal designs](https://www.stat.uga.edu/sites/default/files/users/Mandal%20research/2020_Using_differential_evolution_to_design_optimal_experiments.pdf)
- Non-isothermal (linear ramp) first-order Arrhenius kinetics (Cunha & Oliveira): D-optimal conditions are the lowest
  possible start temperature and the highest heating rate; sampling where the product of fractional concentrations
  is e^-2; estimates are sensitive to sampling times and heating rate (abstract) —
  [UCC record](https://research.ucc.ie/en/publications/optimal-experimental-design-for-estimating-the-kinetic-parameters-4/);
  [J Food Eng 1997 DOI record](https://api.crossref.org/works/10.1016/s0260-8774(97)00047-2)
- Kinetic parameters can be estimated in one step from a single experiment at time-varying temperature, but this
  needs more complicated numerical algorithms than standard nonlinear regression (abstract snippet) —
  [J Food Sci 86 (2021) dynamic-profile paper](https://w1.aua.gr/etda/wp-content/uploads/sites/10/2023/05/J_Food_Sci_86_2021.pdf)
- Predictive-microbiology analogue with a lag phase (Baranyi primary + Ratkowsky secondary model, 4-28 C):
  the joint time-temperature D-optimal design has 5 support points with weight 0.2, including both temperature
  extremes (4 C and 28 C); it cut observations by 42% versus designs used in practice. The D-optimal design had
  c-efficiency of only 0.015 for the temperature (secondary) parameters, whose c-optimal design also sits at the
  temperature extremes (4 C; 26.3-28 C). D-optimal designs were robust to nominal y0/ymax but lost efficiency when
  the lag (lambda) was underestimated — [Munoz del Rio, Casero-Alonso & Amo-Salas 2025, arXiv 2504.19541](https://arxiv.org/html/2504.19541v1)
- Optimal reference temperature removes the Ea-k correlation for a single rate constant (Schwaab & Pinto 2007,
  Chem Eng Sci 62:2750-2764); with several rate constants all correlations cannot be removed simultaneously
  (Schwaab, Lemos & Pinto 2008) — [course copy / snippet](https://eva.fing.edu.uy/mod/resource/view.php?id=189762)
- van Boekel 2021 (J Food Eng 306:110634, full text): recommends global nonlinear (Bayesian) fitting of all
  temperatures at once with multilevel modelling; says measurements within one experiment are most likely
  correlated, "an underestimated problem in kinetics"; multilevel structure should be planned "already at the
  experimental design stage"; rule of thumb 5-6 group levels to estimate between-group effects, and only 3-4
  temperature datasets give limited statistical degrees of freedom whatever method is used; reparameterisation and
  rescaling are needed to avoid strong Ea-k correlation — [van Boekel 2021, open access](https://edepot.wur.nl/546115)
- Chemical-engineering analogue: nonlinear mixed-effects models with batch random effects for batch-reactor kinetic
  data gave less correlated parameters and better diagnostics than fixed-effects Bayesian fits, and greatly reduced
  residual correlation (abstracts) — [D'Ottaviano, Hickman et al. catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........9a44b700137672aa47453e401dbb2c31);
  [ISCRE 25 paper](https://www.aidic.it/iscre25/review/papers/180hickman.pdf);
  [AIChE 2018 abstract "breaking correlations using mixed-effects models"](https://proceedings.aiche.org/conferences/aiche-annual-meeting/2018/proceeding/paper/241f-estimating-kinetic-parameters-batch-data-breaking-correlations-using-mixed-effects-models)
- Pharmaceutical stability practice fits batch as a random intercept, optionally with a random batch-by-time slope —
  [Minitab random-batches method](https://support.minitab.com/en-us/minitab/help-and-how-to/statistical-modeling/regression/how-to/stability-study/methods-and-formulas/methods-for-random-batches);
  [JMP mixed-model stability](https://community.jmp.com/t5/JMPer-Cable/Mixed-model-stability-analysis/ba-p/751903).
  A Bayesian Arrhenius model with a random effect warns that Arrhenius extrapolation can mislead when
  high-temperature data deviate from Arrhenius kinetics (abstract) — [arXiv 2611.17264](https://arxiv.org/pdf/2611.17264)

### Inferences
- A lot time-scale random effect (tau on log rate) is algebraically a random intercept in a regression of lot-level
  ln k on 1/T. With one lot per temperature, the Ea standard error then has a floor of roughly
  R * tau / sqrt(Sxx), where Sxx is the spread of 1/T across independent lots, regardless of how densely each lot is
  sampled. Illustrative calculation (my own, tau 0.1, lot-level only, ignores measurement noise and the
  threshold structure of the project model): current 15/20/25 C, 10.1 kJ/mol (8.6 if the five A1 traces are a
  separate 25 C lot); + second 15 C lot 7.1; + 30 C lot 6.4; + three more 15 C lots 6.1; + 12 C lot that ripens 6.1;
  + one 15 C and one 30 C lot 5.3; + 12 C and 30 C lots 4.7; + two 15 C and two 30 C lots 4.2. Absolute values do
  not match the project Fisher numbers (5.4 current; prior, threshold dynamics and data weighting differ), but the
  ordering is the same as the project's Fisher analysis (30 C and extra 15 C lots both help; several lots beat
  extending one lot). This is why "15 C extended to day 35" helps only modestly: it adds measurements, not lots.
- Literature direction (extremes in 1/T, c-optimal for the parameter of interest) supports: spend new lots at the
  ends of the usable range (about 12-15 C and about 28-30 C), not at 20 C. The usable upper end for tomato is
  limited by heat inhibition of ripening (see the split-lot section), so 30 C is the practical ceiling and should be
  piloted.
- A D-optimal design over all model parameters is a poor proxy when Ea is the target (c-efficiency 0.015 in the
  closest analogue), so the project's Fisher analysis should continue to score designs by Var(Ea) (c-/Ds-criterion),
  not det(FIM).
- Dynamic-temperature designs (step or ramp within one lot) give Ea information inside a lot, which a lot intercept
  cannot absorb; see next section for the postharvest form (physiological time).

### Gaps
- Could not retrieve full texts of Cunha & Oliveira, Brandao et al., Stokes et al. or Schwaab & Pinto (403 or
  paywall); their numerical recommendations above are from abstracts.
- Found no optimal-design paper that treats a lot random effect and Arrhenius temperature dependence together
  (the closest are pharma stability guidance and the batch-reactor NLME work, neither of which derives optimal
  temperatures). Atkinson & Donev and Franceschini & Macchietto were not reached in this pass.
- Found no design study specifically for autocatalytic/threshold (climacteric) models, where Ea information comes
  through the onset time rather than a smooth rate.

## Split-lot / crossed and temperature-shift (transfer) designs in postharvest science

### Takeaway
The standard postharvest remedy is to treat each batch's maturity ("biological age") as a random variable or
fruit-specific initial state and to estimate shared kinetic parameters (including Ea) across batches stored at
several temperatures, often with dynamic temperature histories converted into physiological time. A split-lot
design (each lot divided across all temperatures) makes the lot effect cancel within lot; a temperature step within
a lot gives Ea information that a lot timing offset cannot mimic. No found study set out to separate Ea from lot
timing as its explicit aim, but the Hertog/Tijskens body of work supplies the model structure.

### Cited Findings
- Hertog et al. 2004 (PBT 34:271-284): probabilistic kinetic approach combining colour-change kinetics (time and
  temperature) with biological age as a random variable; tomatoes of three cultivars ('Quest', 'Style', 'Tradiro')
  stored at 12, 15 and 18 C; independent validation on 'Tradiro' at 18 C predicted propagation of biological
  variation from the colour distribution measured at harvest with R2adj = 0.96 (abstract snippets) —
  [KU Leuven Lirias](https://lirias.kuleuven.be/1090377); [PHTNet listing](https://www.phtnet.org/research/download/pdf/wv276.pdf)
- Hertog, Lammertyn, Scheerlinck & Nicolai 2007 (PBT 43(2):183-192): extends the stochastic batch model to dynamic
  temperature conditions by transforming real time into physiological time; describes batch behaviour of tomato
  'Tradiro' colour as a function of time and dynamically changing temperature (abstract read) —
  [PHTNet abstract](https://www.phtnet.org/research/download/pdf/mb608.pdf)
- Hernandez, ..., Hertog & Pedreschi (CI2MA preprint 2020-30, 'Hass' avocado; full text read): 24 batches
  (3 agro-climatic zones x 2 dry-matter harvest stages, plus storage atmosphere), 100 fruit per batch, 4200 fruit
  measured individually and non-destructively from harvest, storage at 5 C then shelf life at 20 C (a built-in
  temperature step). Kinetic parameters, including two activation energies with Tref 288.15 K, were shared by all
  batches; only F0 (firmness at harvest) and E0 (active enzyme at harvest, a maturity measure) were fruit-specific.
  Two-step estimation: generic parameters with batch-level E0/F0, then per-fruit E0/F0 with generic parameters
  fixed. The model explained 87.6% of variation at batch-average level and 93.5% at individual-fruit level;
  firmness at harvest could not discriminate batches —
  [CI2MA preprint pp20-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)
- East et al. / Gwanpua et al. 2018 Hass model (the project's parent model) was calibrated on ethylene, firmness and
  hue of fruit stored at 5, 10 or 20 C (snippet) —
  [catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)
- Truss tomato (Schouten, Huijben, Tijskens & van Kooten 2007, PBT): colour and firmness modelled on biological
  age; batch-average biological age at harvest showed a linear colour-firmness relation that varies per grower but
  not per season (abstract) — [WUR record](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- Tijskens & Evelo 1994 tomato colour model: logistic function with a correction for each fruit's biological age,
  studied at optimal and suboptimal temperatures; usable for integral nonlinear regression (abstract snippet) —
  [IIR Fridoc record](https://iifiir.org/en/fridoc/modelling-colour-of-tomatoes-during-postharvest-storage-101134)
- Temperature-transfer example in tomato: ethylene exposure at 30 or 35 C stimulated ripening relative to 20 C, but
  the effect became apparent only after transfer to air at 20 C; tomatoes perceive ethylene at 30-35 C while
  ripening is impaired there (abstract) — [HortTechnology 2020, DOAJ](https://doaj.org/article/fcd6e7810cc0401da18fd074fc887fbe)
- Avocado: ripening can be interrupted by temporarily lowering temperature (e.g. 7 C), and ripening speed depends on
  initial firmness and ripening temperature (report snippet) — [WUR report](https://edepot.wur.nl/503785)
- Apple precedent for timing climacteric onset from a treatment (the "preclimacteric interval") —
  [JASHS 103(3):388](https://journals.ashs.org/downloadpdf/view/journals/jashs/103/3/article-p388.pdf)

### Inferences
- Split-lot (crossed lot x temperature) design: if each new lot is divided across, say, 15 C and 25 C (or 15/25/30),
  the lot time-scale offset is common to all its sub-series and cancels from the within-lot temperature contrast,
  so Ea is limited by measurement noise and by any lot x temperature interaction, not by tau. Within the project's
  random-effect model this is the single most effective change; it also lets the data test the interaction, which
  the current design cannot. One lot split three ways is worth more for Ea than three unsplit lots.
- Temperature-step within one lot (for example 25 C until a fixed day, then 15 C, or 15 C then 25 C; avocado 5 to
  20 C precedent): with the Hertog physiological-time formulation, a lot timing offset shifts the whole trajectory,
  while Ea changes the slope ratio before and after the step, so the two separate within lot. A step must be timed
  before or during climacteric onset to matter (after the peak, timing information is gone). Avoid steps through
  chilling (<12 C for tomato) or heat-inhibition (>30 C) ranges, which add non-Arrhenius effects.
- Interpreting existing data: because each temperature has one lot, the current Ea estimate should be reported with
  its lot-noise floor (random effect retained) and described as confounded with lot; the five A1 single-condition
  traces help pin tau only if they come from different lots (if they are one lot, they say little about tau).
- Ranked recommendations for future data (combining both sections, highest first):
  1. Split-lot crossed design: each new lot divided across 15 C and 25 C (add 30 C if a pilot shows normal
     ripening), with individual fruit tracked.
  2. Several independent lots at the extremes (15 C and 28-30 C) rather than more measurements of one lot;
     consistent with project Fisher results (three more 15 C lots, 4.4; one 30 C series, 4.8).
  3. Temperature-step series within a lot (step timed near expected onset), analysed in physiological time.
  4. Initial-maturity covariates on every fruit (next section) to shrink the lot effect itself.
  5. Extending a single 15 C series to day 35 (project 4.8): cheap but adds no lot replication; mainly guards
     against "no take-off observed" at 15 C.
  6. A 12 C series only if piloting shows it ripens without chilling effects; otherwise it carries no Ea
     information and risks non-Arrhenius behaviour.

### Gaps
- Found no published ethylene-climacteric study that explicitly divided one lot across temperatures in order to
  separate Ea from lot timing and reported the gain; the recommendation rests on design logic plus the
  Hertog/Tijskens model structure.
- Hertog 2004/2007 full texts (temperature schedules, estimated Ea and its precision, batch structure) were not
  accessible; only abstracts were read.
- No source found quantifying lot x temperature interaction in tomato ripening rates (the key assumption behind
  split-lot cancellation).

## Measurements that pin down initial maturity / biological age (covariates)

### Takeaway
Non-destructive maturity at the start (colour, chlorophyll absorbance I_AD, TRS absorption, chlorophyll
fluorescence, degree-days from flowering) has been used as a per-fruit "biological shift factor" or initial state
inside kinetic models, with shared kinetic parameters that stayed stable across seasons. Measuring this on every
fruit turns part of the lot timing random effect into a known covariate, which shrinks tau and hence the Ea floor.

### Cited Findings
- Nectarine (Tijskens et al. 2007, PBT 45): time-resolved reflectance absorption at 670 nm (flesh chlorophyll)
  expressed as a biological shift factor and linked to softening kinetics; explained variance 81-92% over four
  seasons for 'Spring Bright', kinetic parameters "highly similar" across seasons; the shift factor was normally
  distributed though the raw absorption was skewed (abstract) —
  [WUR record](https://research.wur.nl/en/publications/assessing-harvest-maturity-in-nectarines/);
  [AGRIS](https://agris.fao.org/search/en/records/65dede0e7c7033e84bec28d6). A related study reached 97% explained at
  20 C and 85% at 10 C using biological shift factor theory (snippet) —
  [AGRIS related record](https://agris.fao.org/search/en/records/65deaa787c7033e84beb5a2d). Models using data at
  harvest plus after 24 h shelf life predicted better than harvest-only data (Rizzolo et al., snippet) —
  [WUR record](https://research.wur.nl/en/publications/prediction-ability-of-firmness-decay-models-of-nectarines-based-o/)
- Peach I_AD (A670 - A720, DA-meter; Ziosi et al. 2008): ripening stages defined by ethylene production, and the
  same I_AD ranges matched the same stages in 2003 and 2004; used to class fruit at harvest as pre-climacteric,
  onset of climacteric, climacteric (record) — [Padova record](https://www.research.unipd.it/handle/11577/2440571).
  One study's bands: I_AD 1.6-1.3 pre-climacteric, 1.2-0.8 onset, 0.7-0.0 climacteric (study-specific) —
  [Agronomy 2019, 9(1):10](https://www.mdpi.com/2073-4395/9/1/10/htm). In storage, I_AD change followed a logistic
  curve (abstract) — [ISHS 1154_3](https://ishs.org/ishs-article/1154_3/)
- Apple: I_AD paired with postharvest ethylene to determine ripening stage; thresholds are cultivar-specific —
  [Cocetta et al., HortTechnology 27(1):54](https://journals.ashs.org/view/journals/horttech/27/1/article-p54.xml);
  extension guidance says DA readings should be combined with other indices —
  [Penn State Extension](https://extension.psu.edu/fruit-harvest-determining-apple-fruit-maturity-and-optimal-harvest-date)
- Banana (Jullien, Chillet & Malezieux): green life (thermal time from harvest to climacteric rise) decreases
  exponentially with fruit age in degree-days since inflorescence emergence (base 14 C), r2 = 0.77, versus 0.39 for
  age in days and 0.39 for fruit diameter (abstracts) —
  [AGRIS 2008](https://agris.fao.org/search/en/records/64745bca96fdec8b71b7246f);
  [AGRIS 2001](https://agris.fao.org/search/en/records/65dfe91a6eef00c2cea35205)
- Tomato chlorophyll fluorescence: slow-induction parameters (Fm, Rfd) classified maturity about as well as colour,
  with correlation to hue 0.96 (Fm) and 0.97 (Rfd); fluorescence parameters decrease during ripening (abstracts) —
  [AGRIS](https://agris.fao.org/search/en/records/67598800c7a957febdfaf96d);
  [Rev. Bras. Eng. Agric. Ambient.](https://scielo.br/j/rbeaa/a/fGF3MGgxWqhTPxGJ4gQcncR/abstract/?lang=en)
- Tomato biological variance origin: maturity at harvest; the gap between current colour and the cultivar's minimum
  possible colour explained over 95% of variance in the model (abstract snippet) —
  [AGRIS, Biological variance in agricultural products](https://agris.fao.org/search/fr/records/65dfb9ad63b8185d9cae49d1)
- Tomato days after anthesis: wild-type mean 38 d from anthesis to breaker (n >= 20 per line) —
  [PMC6039764 table](https://pmc.ncbi.nlm.nih.gov/articles/PMC6039764/table/T1); flowers tagged at anthesis with
  mature green defined as the start of the ethylene rise, about 40 d after anthesis —
  [JASHS 109(5):712](https://journals.ashs.org/downloadpdf/view/journals/jashs/109/5/article-p712.pdf)
- Avocado: firmness at harvest did not discriminate batches; the fitted per-fruit E0 did, and was correlated with
  metabolites — [CI2MA preprint](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)

### Inferences
- For mature-green tomatoes (no visible colour difference), firmness and hue at the start are weak maturity
  markers (avocado firmness precedent); chlorophyll-based measures (I_AD, fluorescence) and anthesis tagging
  (days or degree-days after anthesis) are the most promising covariates, because they track the pre-climacteric
  stage that sets onset time.
- In the project model, such a covariate would enter as a regression on the lot or fruit time-scale term (or on the
  initial climacteric state f0), so tau becomes a residual tau; the Ea floor scales with it (halving the unexplained
  lot SD halves the lot contribution to SD(Ea)).
- A cheap substitute when no instrument is available: record harvest date and days after anthesis (or truss
  position) for each lot, plus hue at day 0 by image, and report them as covariates.

### Gaps
- Found no published tomato study that used I_AD, chlorophyll fluorescence or days after anthesis as a covariate
  for time to ethylene climacteric (only classification of maturity stage).
- No source quantifies how much of between-lot onset variance in tomato is explained by such covariates.

## Sampling frequency and timing around climacteric onset

### Takeaway
Information about rate (and therefore Ea) is concentrated where model sensitivities are largest: for lag/onset
models this is the take-off phase, and c-optimal designs for a rate parameter place most observations in the
central (growth) phase. Plateau and post-peak samples add little for Ea; pre-onset baseline points help define the
gap that controls onset timing.

### Cited Findings
- In the lag-growth analogue, c-optimal isothermal designs for the maximum rate put 65-70% of observations at the
  central time points; the joint D-optimal design's sampling times shorten with temperature (final time
  744.7 - 186.8 ln T h), and accepting 95-99% efficiency saved about 48-67% of experiment time —
  [arXiv 2504.19541](https://arxiv.org/html/2504.19541v1)
- Cunha & Oliveira (ramp designs): optimal sampling where the product of fractional concentrations equals e^-2,
  i.e. at intermediate conversion, not at the ends (abstract) —
  [UCC record](https://research.ucc.ie/en/publications/optimal-experimental-design-for-estimating-the-kinetic-parameters-4/)
- FIM-based sampling-time design uses sensitivity matrices (SE-, D-, E-optimal compared on ODE models) —
  [PMC3929304](https://pmc.ncbi.nlm.nih.gov/articles/PMC3929304); the FIM approximation can mislead for strongly
  nonlinear models and should be checked by Monte Carlo —
  [PMC6543167](https://pmc.ncbi.nlm.nih.gov/articles/PMC6543167); optimal times depend on the unknown parameters, which
  motivates robust/Bayesian designs — [Strathclyde 2026 robust sampling-time design](https://strathprints.strath.ac.uk/97281/13/Wang-Yue-CCE-2026-Evaluating-robust-sampling-time-design.pdf)
- van Boekel: measurements within one experiment are correlated, so many points from one run overstate information
  unless modelled — [van Boekel 2021](https://edepot.wur.nl/546115)

### Inferences
- Project-specific (from the project's own earlier finding that timing, not peak height, carries the temperature
  information): sample daily or more often from shortly before the expected onset until the peak at every
  temperature, and especially at the low temperature, where onset is late and uncertain; two to three baseline
  points before onset suffice. Points well after the peak mainly inform decline parameters.
- Because optimal times depend on Ea and the lot offset (unknown), use a robust schedule: dense sampling over the
  plausible onset window from the prior predictive, rather than a schedule optimised at one parameter guess, and
  check the expected Ea SD by simulation (Monte Carlo), not only Fisher information, given the threshold
  nonlinearity already seen (kinked optima, one-sided profiles).
- Adding time points within a lot does not reduce the lot-noise floor on Ea; it only reduces the measurement-noise
  part. Extra effort should go to lots and splits first, then sampling density around onset.

### Gaps
- Found no source on optimal sampling specifically for autocatalytic ethylene climacteric models.
- Did not find quantitative guidance on sampling frequency in tomato ethylene studies beyond the general
  sensitivity-based principles above.
