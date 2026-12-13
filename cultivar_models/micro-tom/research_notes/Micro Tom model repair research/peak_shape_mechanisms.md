# Structural causes of too-broad, too-flat climacteric ethylene peaks in mechanistic ripening models, and published fixes

Scope: development diagnostics only (from `results/phase7_diagnostics_summary_dev.md`; no sealed material opened).
Researched 2026-12-13. The model equations below were read from the project's own simulator
(`model/ailsa_craig/simulate_ac.py`, imported unchanged by the frozen Micro-Tom protocol, section 8). Statements
marked "derived" are my own algebra on those equations, not published findings.

Model as implemented (Gwanpua, Qian & East 2018, Eqs. 1, 2, 4):
- dF/dt = kclim * C/(Km_clim + C) * F * (1 - F)^b_tail (b_tail = 1 in the paper)
- dC/dt = Vmax * dF/dt + p_ripe*F + p_basal - kdiff*(C - C_out) (p_ripe = p_basal = 0 in the paper)
- efflux = kdiff * C (Eq. 4). The simulator also has an optional first-order production lag (`ethylene_rhs_lag`).
- Key structural fact: ethylene production is proportional to the rate of change of the climacteric state, dF/dt,
  not to F or to an enzyme pool. The emitted ethylene curve is therefore the derivative of a logistic-type
  transition.

Diagnostic pattern (residual = observed minus forecast log rate, by time from observed peak): -0.43 (<= -6 d),
+0.15, +0.69, +0.87 (peak), +0.71, -0.43, -1.81 (> 6 d). The post-peak slope error is positive in 6 of 7 series
(median +0.13 per day). Timing accounts for about 45 % of shape error, with lab-dependent peak-day errors of +/-4-5 d.

## Q1. Which mechanisms control peak sharpness in climacteric ethylene models?

### Takeaway
In the Gwanpua structure, peak width is set almost entirely by one rate constant (kclim). The curve's shape is the
symmetric derivative of a logistic, with equal exponential rise and decline rates in log space (derived). The
biology points to an asymmetric shut-down. Tomato ethylene production is switched off at the ACC oxidase (ACO)
step while ACC synthase (ACS) and ACC stay high. So the missing feature is most likely a loss of ethylene-forming
capacity after the peak, not missing gain, substrate depletion or a diffusion lag.

### Cited Findings
**System 1 / system 2 and autocatalytic gain**
- System 1 (basal, auto-inhibitory) and system 2 (autocatalytic) ethylene were defined by McMurchie et al. (1972).
  System 2 drives the ripening rise. In Yokotani et al. (2009), system 1 falls as system 2 begins because
  LeACS6 is under negative feedback — [Frontiers Plant Sci 2018 review, via search](https://frontiersin.org/articles/10.3389/fpls.2018.01647/pdf); [Yahia 2019 ripening chapter](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/Reading%20Assignments/2019-PH_Phys_&_Biochem_of_Fruits_&_Vegs-Yahia/2019-Ch.07-Ripening_&_Senescence-Yahia.pdf)
- Tomato fruit express four ACS genes (LEACS1A, LEACS2, LEACS4, LEACS6). LEACS1A, 2 and 4 rise during ripening.
  LEACS2 and LEACS4 keep rising as ripening progresses, while LEACS1A is transient with a maximum at breaker
  (Barry, Llop-Tous & Grierson 2000, Plant Physiol) — [PMC59060](https://pmc.ncbi.nlm.nih.gov/articles/PMC59060)
- Later reviews assign LEACS1A/LEACS6 to system 1 and LEACS2/LEACS4 to system 2 — [PMC9501751](https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751)

**Where tomato ethylene is shut down after the peak**
- Van de Poel et al. (2012, Plant Physiol, 'Bonaparte', ripened then stored at 18 C) report that "ethylene
  production is shut down at the level of" ACO, while ACS activity increases at the same time. ACO and ACS
  activity both rose 2-3-fold once ripening began. During postclimacteric storage, ACO activity dropped "almost to
  the low activity observed in preclimacteric fruit". ACC levelled off and MACC kept rising. MACC was about 60x
  ACC and is described as "most probably an end product" — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- In the same study, ACC was not limiting after the climacteric (ACC stayed high and ACS activity stayed high).
  SAM declined steadily, but the authors do not present SAM depletion as the cause of the decline — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- Yang-cycle genes are coordinately regulated and highly expressed during postclimacteric ripening, so methionine
  is recycled. This argues against substrate exhaustion at the Met/SAM level — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- A companion ISHS paper from the same group found that ACO in vitro activity declined, and ACS activity rose
  again, during postharvest storage, so "the decline ... must be regulated at the level of ACC-oxidase" — [ISHS Acta Hort. 945_58](https://ishs.org/ishs-article/945_58/)
- Ethephon raised and 1-MCP lowered ethylene production transiently, but by day 8 treated and control fruit were
  similar. The decline "could not be overcome by any of the treatments", so the shutdown looks developmentally
  programmed and only moderately ethylene-sensitive — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)

**Substrate pools and the MACC sink**
- In the Van de Poel et al. (2014) kinetic model, the dead-end MACC branch "might have a strong effect on eventual
  ethylene production". The authors also infer (post-)translational regulation of ACO — [New Phytol 202:952, catalogue record](https://eld.bl.uk/catalog/100024822358_0x000001); [zendy record](https://zendy.io/title/10.1111/nph.12685)
- In the peach ETHY model, emission is "not very sensitive" to the MACC rate constant k4: +/-20 % in k4 gives
  -12 %/+13 % emission (Génard & Gouble 2005, Table I) — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Met and SAM pools are too small to sustain ACC production unless they are continuously regenerated — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)

**Form of the feedback (linear, Michaelis-Menten or Hill)**
- ETHY makes C2H4 stimulate ACO in proportion to concentration (linear, no threshold, no Hill term). A "strong
  positive exponential link" between ACC and C2H4 emerges in the output — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Tongonya, Gwanpua & East (Gwanpua's own group) review whether the Hill equation can describe ethylene
  concentration-response (saturation, sensitivity) for postharvest softening models — [ISHS Acta Hort. 1311_34 (abstract seen in search only)](https://ishs.org/ishs-article/1311_34/)
- General theory: switches built from Hill functions can be bistable, with mapped parameter regions — [arXiv 2104.04227](https://arxiv.org/pdf/2104.04227)

**Respiration coupling and enzyme turnover**
- ETHY produced an "adequate ethylene increase" without any respiratory climacteric. The ATP/respiration terms
  control magnitude strongly: ATP-consumption lambda +/-20 % gives -74 %/+191 % emission; kS (ACS) +146 %/-82 %;
  kO (ACO) +79 %/-78 %; skin permeability -71 %/+134 % — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- ACS protein in wounded tomato tissue turns over fast: apparent in vivo half-life about 58 min, similar to its
  activity half-life — [Turnover of ACC synthase protein in wounded tomato fruit tissue (Plant Physiol 1992)](https://scilit.com/publications/b350468cee220b0b3b8a449730d7da96)
- A Japanese grant summary reports a mechanism-based inactivation half-life for ACS of about 0.5 h (green tissue)
  and 1-3 h (red-ripe isozyme) — [KAKENHI 05276202](https://kaken.nii.ac.jp/en/grant/KAKENHI-PROJECT-05276202) (summary only; secondary)

### Inferences
- **Derived: the Gwanpua ethylene curve is a symmetric logistic derivative.**
  - Saturated regime (C >> Km_clim) with fast exchange (QSS, kdiff large): C ~ (Vmax/kdiff) * kclim * F(1-F).
  - Then F is a logistic in time and the emitted curve is proportional to sech^2(kclim*(t - t_peak)/2).
  - Its full width at half maximum is 2*ln(1+sqrt2)*2/kclim, about 3.53/kclim. The log-scale slope is +kclim
    before and -kclim after the peak.
  - Peak height (scaled by Vmax/kdiff and the free lab scale) and timing (set by f0) are free. Only kclim sets
    width and contrast, and it cannot make the decline faster than the rise.
  - The observed pattern (rise tail roughly matched, -1.81 far after the peak, positive post-peak slope error)
    needs post-peak decline faster than pre-peak rise. The paper structure cannot produce that.
- **Derived: the unsaturated regime does not fix it.** With Km_clim not small, the QSS is
  C = Vmax*kclim*F(1-F)/kdiff - Km_clim (the protocol's take-off threshold).
  - Ethylene is positive only for F between f* and 1-f*. It approaches zero exponentially at both ends at rate
    kclim*sqrt(1 - 4*theta/kclim).
  - That is still symmetric, and slower than kclim, so the curve is even broader.
  - The threshold structure therefore broadens, rather than sharpens, the tails at a given kclim.
- **Gain, not shape:** system-2 gain in this model is the product Vmax*kclim/kdiff relative to Km_clim (theta).
  Raising the gain raises height and moves take-off earlier. It does not change the width-to-rate relation.
  "Missing system-2 gain" is therefore not a sufficient explanation for broadness.
- **The best-supported biological cause is ACO capacity loss after the peak.**
  - Tomato decline is ACO-limited while ACC and ACS stay high (Van de Poel 2012).
  - In Gwanpua terms, the ethylene-forming capacity multiplying dF/dt should fall as F goes to 1 faster than
    (1-F) alone.
- **Substrate depletion (SAM/ACC) is poorly supported for tomato.** ACC is not limiting after the peak, and the
  Yang cycle is up-regulated. MACC conjugation is a sink, but ETHY shows low sensitivity to it. It is a weaker
  candidate than ACO loss.
- **Enzyme-turnover lags are hours (ACS half-life about 1 h).** Day-scale peak broadness cannot come from enzyme
  synthesis lags unless they are explicitly slow. The simulator's optional production lag (k_lag) can only
  smear, and so broaden, the curve.
- **Caveat on the diagnostic.** Part of the "hump" in residual against time from the observed peak is a timing
  artefact. A forecast that is correctly shaped but displaced by +/-4-5 d also gives positive residuals at the
  observed peak and negative ones in the tails. Shape claims should rely on the time-aligned (shift-optimised)
  residuals and on the direct-fit underpeaking (sigma 0.74 against 0.3 expected), which are free of timing error.

### Gaps
- No ACO protein half-life for ripening tomato was found (Van de Poel 2012 notes five ACO isoforms, which
  complicates any single turnover rate).
- I could not read the full Van de Poel 2014 New Phytologist model, the 2024 bioRxiv preprint (HTTP 403), or its
  2025 J Exp Bot version. Their exact ACO regulation terms, degradation constants and peak-fit quality are
  unverified.
- The Tongonya/Gwanpua/East Hill review abstract was seen only in search snippets (HTTP 429 on fetch). No
  published Hill coefficient for system-2 ethylene autocatalysis in tomato was found.
- I found no published ODE model that explicitly makes system-2 feedback cooperative (Hill n > 1) and reports
  peak width.

## Q2. Which published mechanistic models reproduce sharp peaks, and how? Which fixes keep five states?

### Takeaway
No published mechanistic model I could verify reports peak width or sharpness as a fit metric.
- ETHY (peach) has no post-peak decline mechanism at all.
- The Leuven tomato kinetic models (Van de Poel/Hertog/Geeraerd) get the post-climacteric decline by down-regulating
  ACO through gene-expression inputs. The decline is driven by external data, not emergent.
- The structural lesson that transfers is to give the ethylene-forming capacity its own post-peak loss.

### Cited Findings
- **ETHY (Génard & Gouble 2005, Plant Physiol 139:531, peach).**
  - Structure: ACC synthesis proportional to ATP (respiration); ACO step needing O2 and inhibited by CO2;
    C2H4 stimulating ACO linearly; MACC sink k4 = 0.001 h^-1; Fickian skin efflux with permeability
    2x10^-3 m h^-1; growth dilution.
  - Fitted kS = 0.778 h^-1 and kO = 0.268 h^-1.
  - C2H4 RMSE 8-234 (mean 89) umol h^-1 m^-3.
  - No ACO decay or inactivation term, no age-dependent enzyme loss, and no half-lives. Peak width is not
    quantified. "Sharp" in the paper refers to the literature, not model output — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- **ETHY failure modes:** with constant ATP the fit was poor (RMSE 131), and it under-predicted C2H4 at high
  leaf:fruit ratio. MACC was predicted to rise where data showed a decrease. Internal O2/CO2 stayed flat,
  against tomato and cantaloupe data — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- **Van de Poel et al. 2014 (New Phytol 202:952).**
  - A transcriptomics-based kinetic model of the whole ethylene biosynthesis pathway through development and
    ripening of tomato. Transcript levels drive protein abundance and activity.
  - It predicts ethylene production and metabolite and protein changes from gene expression alone.
  - It points to (post-)translational ACO regulation and a strong MACC effect — [catalogue record](https://eld.bl.uk/catalog/100024822358_0x000001); [search summary of researchportal.be project page](https://researchportal.be/en/node/161898) (fetch blocked; summary states the post-climacteric decline "is achieved through the regulation of ACC oxidase")
- **Leuven 2024 preprint / 2025 J Exp Bot.**
  - "Kinetic modeling of ethylene biosynthesis and signaling pathways in ripening tomato fruit" extends the model
    to receptors, CTR, EIN2 and downstream signalling with feedback into biosynthesis. It covers ripening plus
    postharvest storage and is validated on off-vine fruit.
  - The 2014 transcript-to-protein link is described as implicit because protein data were lacking.
  - ACO3, ACO5 and ACO6, not only ACO1, contribute — [bioRxiv 10.1101/2024.08.26.607967](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf) (abstract-level only)
- **Kinetic models of tomato softening enzymes (van Dijk et al. 2006, Tijskens line).** Polygalacturonase is
  modelled as self-initiated, autocatalytic production. Pectin methylesterase activity decays exponentially. In
  mango, Schouten et al. (2018, with Tijskens) assume a fixed post-climacteric ethylene level and note that
  PE/PME activity falls after the climacteric peak — [Frontiers Plant Sci 2018, 10.3389/fpls.2018.01647](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full)
- **Gwanpua, Qian & East 2018 (Postharvest Biol Technol, pp. 12-22).** An autocatalytic ethylene model coupled to
  softening and hue, calibrated on 'Hass' at 5/10/20 C in air or 1 or 10 uL/L C2H4, with Arrhenius and
  diffusion keywords — [record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)

### Inferences
Candidate fixes, ordered by how well they match the diagnostics and how little structure they add. All are my
proposals derived from the cited biology and the model algebra. None is a published repair of the Gwanpua model.
1. **Capacity loss tied to climacteric progress (keeps 5 states; 1 extra parameter).**
   - Make the production coefficient decline as F completes, for example Vmax_eff = Vmax*(1-F)^c, so that
     dC/dt = Vmax*(1-F)^c*dF/dt - kdiff*C. The F equation is unchanged.
   - Derived: in the saturated QSS regime the emitted curve goes as F(1-F)^(1+c). The log slope is about +kclim
     before the peak and -(1+c)*kclim after it. The peak moves to an earlier F and is sharper on the falling
     side.
   - This is the direct counterpart of the documented ACO shutdown with ACS and ACC still high (Van de Poel 2012).
   - It targets the -1.81 late-tail residual and the positive post-peak slope error, and leaves the take-off
     threshold f* (which uses the F equation) unchanged.
   - This seems to be the cheapest form of the protocol's V3 "post-peak capacity-loss" variant. Its pre-declared
     trigger was not met, so using it would need a logged deviation.
2. **Change the F-equation tail exponent b_tail (keeps 5 states; already in the code; 1 parameter).**
   - Derived: b_tail < 1 makes F reach 1 in finite time, so dF/dt, and with it ethylene, falls to zero abruptly.
     That gives a sharp post-peak cut-off.
   - b_tail > 1 gives a slow power-law tail (worse).
   - Unlike option 1, it also moves f* and couples into timing. It is a phenomenological Richards-type change
     with less direct biological meaning.
3. **Cooperative (Hill) feedback C^n/(Km^n + C^n) with n > 1 (keeps 5 states; 1 parameter).**
   - Derived: the QSS for C then has a fold. The high-ethylene branch disappears in a saddle-node when
     F(1-F) falls below a critical value, so ethylene crashes abruptly instead of tailing off exponentially.
     Take-off also becomes switch-like.
   - It needs a positive basal seed (p_basal > 0, which exists in the code) to leave C = 0. The project already
     treats a positive gas seed as an assumption.
   - Risk: worse identifiability with Km_clim. Gwanpua's group has itself discussed Hill forms (Tongonya et al.).
4. **Explicit ACO-activity state with developmental decay (adds a 6th state: new pathway, flag).**
   - dA/dt = induction(C or F) - kloss(F)*A, with production proportional to A.
   - This is closest to the Leuven models and to Van de Poel 2012. It breaks the five-state architecture and
     needs ACO data to identify.
5. **MACC sink or SAM depletion (adds states: new pathway, flag).** Weakly supported for tomato (see Q1). Not
   recommended.
6. **Not recommended for sharpening:** freeing kdiff, adding the production lag (k_lag), or adding respiration
   coupling. Each adds smoothing or magnitude effects, not asymmetric sharpening (see Q4 and ETHY sensitivities).
- **Shared kclim:** kclim is shared across series while f0 is per-series. If labs differ in transition speed, one
  shared kclim is a compromise and underpeaks the sharpest series even in direct fits. Option 1 decouples rise
  rate (kclim) from fall rate ((1+c)*kclim) and so may reduce this compromise. A per-lab kclim would be a
  modelling choice with identifiability cost.

### Gaps
- No published model reports a peak-width metric or a residual-vs-time-from-peak diagnostic to compare against.
- Pech/Bouzayen-group work found here is regulatory (transcription factors, ERFs, auxin crosstalk), not ODE models
  of ethylene kinetics — [PMC4677914](https://pmc.ncbi.nlm.nih.gov/articles/PMC4677914); [PMC9806557](https://pmc.ncbi.nlm.nih.gov/articles/PMC9806557). I found no Pech/Bouzayen kinetic ODE model.
- No Hertog-led model of post-peak tomato ethylene was verified beyond his co-authorship of the Leuven models. An
  apple 1-MCP ripening model was mentioned in search results but not checked.
- The Barry & Giovannoni system-1/2 review itself was not opened. System-1/2 facts here come from Barry et al.
  2000 and secondary reviews.

## Q3. Is a post-peak loss of ACC oxidase activity, or of climacteric capacity, documented for tomato? At what rates?

### Takeaway
Yes, qualitatively. Postclimacteric tomato loses ACO transcript, protein and in vitro activity, almost back to
preclimacteric levels, while ACS activity rises again and ACC accumulates. The decline resists ethephon and 1-MCP.
No published first-order rate or half-life for this loss was found.

### Cited Findings
- 'Bonaparte' tomato, greenhouse at 23/21 C, postharvest at 18 C, sampled from RR to RR+12 d:
  - ethylene peaked at the orange stage and then "decreased close to, without quite reaching, the basal level";
  - ACO activity dropped during storage "almost to the low activity observed in preclimacteric fruit";
  - ACO1 transcript and protein both fell;
  - ACS activity rose again at the end of ripening — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- The decline is regulated at ACO: ACO activity declining and ACS activity increasing during postharvest storage — [ISHS 945_58](https://ishs.org/ishs-article/945_58/)
- The shutdown is developmentally programmed and only moderately ethylene-sensitive. Ethephon (300 uL) and 1-MCP
  (5 uL/L) effects were gone by day 8. Candidate regulators named as hypotheses: loss of HB-1 activity, and AP2a
  and other ERFs — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- Kinetic modelling of the same system inferred (post-)translational regulation of ACO — [New Phytol 2014 record](https://eld.bl.uk/catalog/100024822358_0x000001)
- A related fruit-enzyme model treats PME activity as decaying exponentially in time (tomato), and PE/PME activity
  falls after the climacteric in mango — [Frontiers 2018](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full)

### Inferences
- Rough bound (derived, low confidence): a 2-3-fold fall in ACO activity over at most about 12 d at 18 C implies
  an effective first-order loss of at least ln(2 to 3)/12, about 0.06-0.09 d^-1.
  - This is only a lower bound from the sampling window. The real fall may be faster, and the exact values are in
    figures I could not read.
  - Converting to 25 C needs an activation energy, which is unknown for this process.
- The observed Micro-Tom post-peak log decline is faster than the model by a median of 0.13 d^-1 (up to 0.58).
  That is the same order as, or larger than, the bound above. It fits a capacity-loss term with c of order 0.1-1
  in option 1 of Q2, but the number must come from the development fit, not from this bound.
- Because the decline resists ethylene manipulation, a loss term tied to developmental progress (F) is more
  faithful than one tied to C. That also suits the five-state form (option 1 of Q2).

### Gaps
- No ACO half-life, inactivation constant or Arrhenius parameter for postclimacteric tomato was found.
- No data were found for Micro-Tom specifically; the evidence is from 'Bonaparte'.
- Numeric ACO activity time courses are only in figures of PMC3490579 (not machine-readable here).
- On-vine and off-vine fruit may differ. The 2024 Leuven preprint validates off-vine but its content was not
  accessible.

## Q4. Does making the diffusion/exchange rate kdiff free versus fixed change peak width?

### Takeaway
Hardly, and never towards sharper peaks.
- At kdiff = 15 d^-1 the internal-to-external exchange time constant is about 1.6 h, far shorter than a
  multi-day peak.
- In the Gwanpua structure, kdiff enters peak height and threshold only through theta = kdiff*Km_clim/Vmax, so it
  is not separately identifiable (as the project already found for Ailsa Craig).
- The fast-exchange (QSS) limit is the sharpest the model can be. A slower kdiff only adds exponential smoothing
  and a slower tail.

### Cited Findings
- Tomato (cv. 'Ace') gas exchange is over 97 % through the stem scar. Skin resistance is about 280,000 s/cm,
  stem-scar resistance about 300 s/cm, and combined whole-fruit resistance about 7,800 s/cm (Cameron & Yang 1982,
  Plant Physiol 70:21, ethane-efflux method) — [scilit record](https://scilit.com/publications/2d451ff3b2238e05bdde150147a83aa3); [zendy DOI 10.1104/pp.70.1.21](https://zendy.io/pdf-viewer/10.1104/pp.70.1.21)
- Internal gas exchange is described as first order, dC_in/dt = K(C_out - C_in) — [FSHS refereed paper, via search](https://journals.flvc.org/fshs/article/download/86595/83511/108464)
- In ETHY, skin permeability changes peak magnitude strongly (+/-20 % gives -71 %/+134 %). No width effect is
  reported — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- KU Leuven work simulates effective ethylene diffusivity in tomato tissues. It is tissue-scale and gives no
  whole-fruit time constant — [lirias 712988](https://lirias.kuleuven.be/retrieve/712988)

### Inferences
- Derived time constants:
  - 1/kdiff = 1/15 d, about 1.6 h at 25 C (10 and 25 d^-1 give 2.4 h and 1.0 h).
  - Back-of-envelope from Cameron & Yang for a 100 g sphere (A about 106 cm^2, V about 102 cm^3):
    k = A/(R*V) is about 1.3x10^-4 s^-1, or about 11 d^-1 (tau about 2 h). This ignores tissue solubility, which
    would slow it somewhat.
  - So the registered kdiff = 15 d^-1 is physically plausible. Micro-Tom's smaller fruit would, if anything,
    exchange faster, although stem-scar dominance makes area scaling uncertain.
- Derived: with C following production through a first-order exchange, the emitted curve is the QSS curve
  convolved with an exp(-kdiff*t) kernel. At kdiff >> kclim this is negligible (lag about 1/kdiff, under 0.1 d).
  - If kdiff fell to the order of kclim (only possible if freed and pushed to implausibly low values), the peak
    would get broader, lower and more right-skewed, with a slower post-peak decline. That is the opposite of
    what the data need.
- Freeing kdiff (protocol variant V1) should therefore not be expected to fix the broadness. Any likelihood gain
  would come from the theta trade-off with Km_clim and Vmax, which the Ailsa Craig work showed is not separately
  identifiable.
- Measurement set-up matters more than skin diffusion for apparent width. Closed-jar accumulation periods (hours)
  and sparse sampling (days apart) both low-pass the observed curve. They make data look broader, not sharper, so
  they cannot explain sharper-than-model data.

### Gaps
- I found no published model that varies a fruit-exchange constant and reports its effect on climacteric peak
  width. The conclusions here are derived from the model algebra.
- No Micro-Tom (or cherry-tomato) skin or stem-scar resistance was found. The Gwanpua avocado kdiff value
  was not re-read from the paper here.
- The Cameron & Yang full text was not opened. The resistance values come from search-result text quoting it.

---
Download note: one PDF fetched during the search (lirias retrieve/567961) turned out to be an unrelated 2018
Frontiers article. It was saved automatically by the fetch tool to its session tool-results folder, not to the
research downloads folder, and was not used. No other files were downloaded.
