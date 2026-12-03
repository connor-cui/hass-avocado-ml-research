# Asymmetric climacteric ethylene peak in tomato: mechanisms and minimal model extensions

Scope note: research carried out 2026-12-02, read-only, no files downloaded on purpose. One WebFetch of a
non-target PDF was auto-cached by the tool in the session tool-results folder; it was not used.
Context: the Stage 3 audit (`results/ailsa_craig_fit/stage3_audit.md`) found the pooled Ailsa Craig data
peak asymmetrically (template rise SD 1.5 d, decline SD 7.2 d). Under fast exchange, Gwanpua Eq. 2
makes efflux = Vmax*df/dt of a logistic, which gives a near-symmetric pulse. Stage 4
(`stage4_audit.md`) tested "ripe" (p*f in dC/dt) and "tail" ((1-f)^b in df/dt). Neither passed the
pre-set rule.
Status labels used below: **[verified]** = read in full text or an abstract fetched this session;
**[snippet]** = seen only in search-result summaries; **[unverified]** = from prior knowledge, not
checked this session.

## 1. What causes the post-climacteric decline of tomato ethylene production?

### Takeaway
The best tomato evidence (Van de Poel et al. 2012) points to loss of ethylene-forming capacity at
ACC oxidase. ACO1 transcript, ACO protein and in vitro ACO activity all fall after the peak. This
decline is developmentally programmed and only moderately ethylene-sensitive. ACC substrate limitation is
contradicted, because ACC stays available while ethylene falls. MACC conjugation and receptor feedback are
minor or unproven as drivers of the decline.

### Cited Findings
- Van de Poel et al. 2012, *Plant Physiol* 160:1498-1514, DOI 10.1104/pp.112.206086 (cv. Bonaparte).
  Ethylene peaks at the orange stage, then falls "close to, without quite reaching, the basal level"
  during postclimacteric development. Detached red fruit stored 14 d show the same decline. **[verified]**
  — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/)
- Same paper: fruit left on the plant had significantly higher postclimacteric ethylene production than
  detached fruit (P < 0.05). Detachment raised ACS2 expression within 5 d. On-vine red fruit showed no rise
  in ACS activity, while detached fruit did. So whether fruit are attached or detached changes the tail.
  **[verified]** — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/)
- Same paper: ACO1 is the only ACO gene still elevated postclimacteric, and its expression, ACO protein
  and ACO activity decline during storage. ACO protein peaks around breaker to pink and decreases from
  red ripe onward. In vitro ACO activity falls "almost to the low activity observed in preclimacteric
  fruit". ACO3 drops to a very low level from light orange. **[verified]** —
  [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/)
- Same paper: the authors conclude ACO is rate-limiting for postclimacteric ethylene. ACS activity
  (in vitro) falls at light orange to orange, then rises again late and in storage, and ACS2 and ACS4 peak
  again postclimacteric. High ACS with low ACO gives ACC accumulation. They state ACC is not limiting
  postclimacteric. **[verified]** — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/)
- Same paper, substrates: SAM peaks at breaker, before the ethylene maximum, and then declines steadily.
  ACC levels off during storage. MACC keeps rising slowly, is about 60x ACC, and is "most probably an end
  product". The authors do not invoke rising conjugation as the cause of the decline. **[verified]** —
  [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/)
- Same paper, feedback test: in red fruit, 1-MCP (5 uL/L, 24 h) and ethephon gave only transient
  effects, with no difference from controls by 8 d. The shutdown is "developmentally programmed" and "only
  moderately ethylene sensitive". The proposed function is to delay senescence until seed dispersal.
  **[verified]** — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/)
- Nakatsuka et al. 1998, *Plant Physiol* 118:1295-1305, DOI 10.1104/pp.118.4.1295. Ethylene peaks at the
  red stage and declines "slightly" thereafter. LE-ACS2 and LE-ACS4 rise from turning to pink, then
  decline slightly. LE-ACS2, ACS4, ACO1 and ACO4 accumulate by positive feedback, and 1-MCP blocks this.
  LE-ACS6, the system-1 gene, is under negative feedback. NR receptor mRNA rises sharply at turning and
  stays high. The paper proposes NR as a possible system-1 to system-2 switch, not a cause of the decline.
  **[verified]** — [PMC34745](https://pmc.ncbi.nlm.nih.gov/articles/PMC34745/)
- Barry, Llop-Tous & Grierson 2000, *Plant Physiol* 123:979-986. System-2 ethylene is initiated and
  maintained by ethylene-dependent induction of LE-ACS2. LE-ACS6 underlies auto-inhibitory system-1
  ethylene. **[snippet]**. The DOI 10.1104/pp.123.3.979 follows the journal pattern and is
  **[unverified]**. — [search-linked PMC record](https://pmc.ncbi.nlm.nih.gov/articles/PMC59060)
- Alexander & Grierson 2002, *J Exp Bot* 53:2039-2055 (review of ethylene biosynthesis and action in
  tomato), DOI 10.1093/jxb/erf072. **[unverified; not fetched this session]**
- Nguyen et al. 2025, *J Exp Bot* 76:6453-6471, DOI 10.1093/jxb/eraf055. Ethylene biosynthesis across
  on-vine, off-vine, winter and summer conditions was "largely driven by gene expression". All ACO members
  except ACO3 "can be explained by their gene expression". The modelled SAM declines early in ripening.
  **[verified]** — [OUP full text](https://academic.oup.com/jxb/article/76/21/6453/8016400);
  [Europe PMC record](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=%22kinetic%20modelling%20approach%22%20AND%20ethylene%20AND%20tomato%20AND%20Nguyen&format=json&resultType=core)
- Van de Poel et al. 2014, *New Phytol* 202:952-963, DOI 10.1111/nph.12685. The model suggests the MACC
  side branch "might have a strong effect" on ethylene production and points to possible
  (post-)translational regulation of ACO. **[snippet: abstract-level]** —
  [zendy record](https://zendy.io/title/10.1111/nph.12685)

### Inferences
- The decline is best treated as decay of an ethylene-forming capacity that was induced during the
  transition, mainly ACO amount or activity. The evidence is the coordinated fall in ACO1 mRNA, ACO
  protein and in vitro activity while ACC stays available. A pool that empties, such as ACC or SAM
  depletion, fits the evidence worse. The SAM decline is real, but ACC does not run short, so SAM is not
  the bottleneck.
- The decline barely responds to 1-MCP or ethephon at red stage. A term driven by internal C, such as
  receptor desensitisation or negative feedback through C, is therefore poorly supported. The decay term
  should depend on time or development, not on C.
- Attached and detached fruit differ in the size of the tail. Labs that sampled on-vine fruit and labs
  that sampled harvested fruit may therefore genuinely differ in tail shape. This is a plausible, untested
  explanation for one lab (LI20) being hurt by a shared extension. Check LI20's protocol.
- MACC is an ACC sink about 60x larger than ACC, but its rise is slow and the authors call it an end
  product. Modelling it needs ACC and MACC data that the efflux-only Ailsa Craig series do not have.

### Gaps
- No protein half-life for tomato ACO was found in the text read. Nguyen 2025 parameter values (k_d,ACO,
  k_d,ACS, k_dif) sit in tables or supplements that could not be extracted. So no literature prior for
  the decay rate is available from this search.
- Alexander & Grierson 2002 and the full Barry 2000 text were not fetched. Their details are from memory
  or search snippets.
- Tissue-level data were not read: Van de Poel et al. 2014, *BMC Plant Biol* 14:11, DOI
  10.1186/1471-2229-14-11, on locular gel versus pericarp. **[snippet only]** Whole-fruit efflux may mix
  tissues that decline at different rates.
- No quantitative post-peak decline rates for Ailsa Craig specifically were found in the primary
  molecular papers. Bonaparte and the Nakatsuka cultivar differ.

## 2. How do published kinetic/ODE ethylene models represent the decline?

### Takeaway
The detailed tomato models from the Leuven group (Van de Poel 2014; Nguyen 2025) get the decline mainly
from measured transcript inputs. ACO mRNA falls, ACO protein follows through first-order turnover
(dACO/dt = kp*mRNA - kd*ACO), and ethylene falls with it. The decline is driven by data, not produced
by the model's own dynamics. These models carry dozens of parameters with known identifiability
problems. ETHY (peach) covers only on-tree development up to harvest and has no decline mechanism.
No published model was found that uses a gamma- or lognormal-shaped rate law for the climacteric
decline.

### Cited Findings
- Nguyen 2025 (JXB): each ACO isozyme follows d[ACO_i]/dt = f_HKG*k_p,ACO_i*[ACO_i mRNA] - k_d,ACO*[ACO_i].
  The degradation rate is shared, and translation rates are specific to each isozyme. ACS is pooled:
  d[ACS]/dt = f_HKG*k_p,ACS*sum[ACS mRNA] - k_d,ACS*[ACS]. ACC is produced by k_ACS*SAM*ACS and consumed by
  ACO and k_MACC. Ethylene follows d[C2H4]/dt = sum k_ACO_i*ACO_i*ACC - k_dif*(C2H4 - C2H4_inf). SAM is an
  estimated piecewise cubic Hermite curve with 6 knots. The revised model makes k_MACC time-dependent
  (another 6-knot curve). **[verified]** —
  [OUP full text](https://academic.oup.com/jxb/article/76/21/6453/8016400)
- Nguyen 2025 parameter burden, as counted by the fetch tool from Table 3: about 24 season-specific
  parameters per season (48 total), 3 shared, 11 fixed, plus SAM knots. Estimation used weighted least
  squares (Levenberg-Marquardt, OptiPa) in stages. Correlated groups were found (k_p,ACO3 with k_ACO3; k_p,ACS,
  k_d,ACS with k_ACS), and one parameter per group was fixed. Dimer-binding parameters were unidentifiable.
  Uncertainty came from 150 bootstrap runs. The authors say parameters "remain relatively undefined" and
  that in vitro ACS activity "could not be well modeled". **[verified, counts approximate]** —
  [OUP full text](https://academic.oup.com/jxb/article/76/21/6453/8016400)
- Nguyen 2025 states the earlier Van de Poel 2014a model had no protein abundance data and assumed ACO1
  was the main contributor to ACO activity. In both models, biosynthesis was "largely dictated by the gene
  expression data". **[verified]** —
  [OUP full text](https://academic.oup.com/jxb/article/76/21/6453/8016400)
- Van de Poel 2014 (New Phytol): a transcriptomics-based kinetic model linking gene expression, protein and
  enzyme activity across the whole pathway. It predicts ethylene from expression data alone and was
  validated on ripening mutants. **[snippet]** —
  [researchportal record via search](https://researchportal.be/nl/node/3923825);
  [zendy](https://zendy.io/title/10.1111/nph.12685)
- Génard & Gouble 2005, ETHY, *Plant Physiol* 139:531-545, DOI 10.1104/pp.105.063339 (peach, on-tree).
  ACC balance with ACS and ACO activities, both up-regulated in proportion to internal ethylene
  (autocatalysis). ACS supply scales with ATP. ACO has O2/CO2 Michaelis-Menten terms. MACC conjugation
  uses k4 = 0.001 h-1, fixed to literature. Efflux follows Fick's law with size-dependent permeability.
  Only k_s (0.778 h-1) and k_o (0.268 h-1) were fitted to ethylene data, out of about 15 parameters. No enzyme
  decay or decline mechanism appears in the text read. Emission was very sensitive to k_s, k_o, the ATP
  consumption rate and temperature (+5% temperature gave +31% emission). **[verified]** —
  [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401/)
- Apple models from the same Leuven group (Bulens et al.; Gwanpua et al. 1-MCP model) use a "climacteric
  switch factor" and a system I to system II transition. The 1-MCP model explains >96% of variation in
  ethylene, firmness and colour. **[snippet; decline mechanism not checked]** —
  [ISHS 1154_6](https://ishs.org/ishs-article/1154_6/); [lirias](https://lirias.kuleuven.be/451544)
- Hertog et al. 2016 kiwifruit softening model uses an ethylene-activated autocatalytic enzyme system.
  **[snippet, via a 2018 Frontiers paper]** —
  [Frontiers 10.3389/fpls.2018.01647](https://frontiersin.org/articles/10.3389/fpls.2018.01647/pdf)

### Inferences
- The common mechanistic motif for a decline is first-order turnover of an enzyme pool whose production
  is switched on and later switched off. In the Leuven models the switch-off comes from mRNA data. In a
  model with no transcript inputs (Gwanpua-type), the simplest stand-in is to drive enzyme synthesis with
  the transition rate itself (df/dt) and let it decay at a constant rate. This is the same equation form
  as Nguyen Eq. 1, with df/dt standing in for ACO mRNA.
- Models that fit the decline well (Nguyen) need transcript, protein and metabolite data and 50+
  parameters. That route is not available for 13 efflux-only literature series.

### Gaps
- Equation-level detail and parameter values of Van de Poel 2014 were not obtained (paywalled). Whether
  it had any term for ACO post-translational inactivation is unknown.
- No banana or apple model with explicit ACO inactivation was found in the time available. Hertog/Tijskens
  enzyme-denaturation formulations for ethylene were not located. No literature use of gamma or lognormal
  rate laws for climacteric ethylene was found. Absence of evidence here reflects limited searching
  (15 tool calls), not proof that none exist.

## 3. Most parsimonious extension (one or two parameters) and the data that would identify it

### Takeaway
The recommended single-parameter extension is an ethylene-forming capacity pool A (lumped ACO
activity). A is induced by the climacteric transition and decays first-order:
dA/dt = k_A*(Vmax*df/dt - A), with dC/dt = A - kdiff*C. It nests the current model exactly as
k_A -> infinity. Its one parameter, the decay half-life ln2/k_A, has a clear biological meaning backed
by the measured post-peak fall in ACO1, ACO protein and ACO activity. A literature prior for its value
was not found. The Stage 3 template's 7.2 d decline SD suggests a time constant of about 4-7 d.

### Cited Findings
- Biological basis for capacity decay: ACO1 mRNA, ACO protein and ACO activity decline after the peak,
  ACO is rate-limiting, and ACC is not limiting. **[verified]** —
  [Van de Poel 2012, PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/)
- Basis for a decay term independent of C: red-fruit responses to 1-MCP and ethephon are transient only.
  **[verified]** — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/)
- Precedent for the rate-law form (first-order protein turnover driven by an induction signal):
  [Nguyen 2025 Eq. 1-2](https://academic.oup.com/jxb/article/76/21/6453/8016400) **[verified]**

### Inferences
- **Why the existing extensions behave as observed.**
  - "ripe" (p*f): adds production proportional to f, so a fully ripe fruit keeps producing ethylene at a
    plateau p indefinitely. This is a step, not a decline. That explains why it helps where the tail is
    long and harms a lab whose tail returns near baseline (possibly LI20, unconfirmed). Van de Poel 2012
    measured a decline to near basal, so a pure plateau is the wrong shape.
  - "tail" ((1-f)^b): makes the logistic a Richards-type curve, which skews df/dt. But the skew is tied to
    the same state f that sets peak timing. b is therefore confounded with kclim and f_clim,0. That fits
    the observed pattern of better in-sample fit and worse prediction. It also has no single molecular
    counterpart.
- **Recommended form (1 parameter):**
  - `dA/dt = k_A * (Vmax * df/dt - A)`; `dC/dt = A - kdiff*C`; efflux = kdiff*C. df/dt keeps
    Gwanpua's logistic-with-MM form. Hue/enzyme coupling stays through C.
  - Nesting: as k_A -> infinity, A = Vmax*df/dt, which is the current model exactly. A likelihood-ratio
    test or profile on tau = 1/k_A (tau = 0 is the parent model) is therefore available.
  - Shape: under fast exchange (kdiff = 15 d-1 >> k_A), efflux ≈ A. A is the symmetric df/dt pulse
    (SD about 1.5 d) convolved with exp(-k_A t). The result rises fast and falls exponentially with time
    constant tau, returning to near zero. That matches the Van de Poel 2012 shape.
  - Scale: matching a 7.2 d decline SD suggests tau of roughly 4-7 d (k_A about 0.15-0.25 d-1 at 25 C).
    This is an estimate from the project's own template, not a literature value.
  - Time-scale separation from kdiff (about 0.2 vs 15 d-1) means k_A should not be collinear with
    kdiff or Km_clim, unlike the existing kdiff-Km pair.
  - Peak timing depends mainly on f_clim,0 and kclim, rise width on kclim (and Km), decay on k_A, height on
    Vmax. Each data feature maps mainly to one parameter, a good sign for structural identifiability.
    There is one caveat: when tau is comparable to the rise width, the peak height falls and shifts
    later, so Vmax and k_A become partly correlated.
- **Consequences to check:**
  - C now stays elevated longer, which slightly accelerates late f through the MM term. It also prolongs
    hue-enzyme activation. Hue fits for the tomato baseline must be re-checked, as the AGENTS.md rules
    require.
  - k_A should be shared across labs and fixed in Arrhenius terms (Ea not identifiable from 20-25 C data,
    as with Ea_clim).
- **Two-parameter variants, only if the 1-parameter form fails the pre-set rule:**
  - (a) k_A plus a small basal floor b (system-1 or wound ethylene) for series that plateau above zero.
  - (b) k_A plus a binary covariate for attached vs detached fruit, which scales k_A or the tail. This is
    justified by Van de Poel 2012's on-vine vs detached difference, but needs protocol metadata per lab.
- **Not recommended as minimal:**
  - ACC/SAM depletion pool: contradicted for tomato, because ACC is not limiting.
  - MACC branch: needs ACC/MACC data, and Nguyen found k_MACC must vary with time.
  - Receptor or negative-feedback desensitisation: the decline is only moderately ethylene-sensitive, and
    these terms add C-dependent dynamics the data cannot separate.
  - A gamma kernel via a chain of two A-compartments (linear chain trick) is possible but adds shape with
    little biological anchor.
- **Data that would identify k_A:**
  1. Ethylene sampled every 1-2 d for at least 7-10 d after the peak (spanning ≥1.5 tau), at constant
     25 C, in detached fruit.
  2. Ideally, an independent check of the time course: in vitro ACO activity or ACO protein (Western blot)
     on the same fruit, compared against exp(-k_A t).
  3. ACC content, to confirm no substrate limitation.
  4. A red-stage 1-MCP arm. The model predicts only a transient response if the decay does not depend on
     C.

### Gaps
- Fitted k_A values for the 13 Ailsa Craig series have not been computed. Whether the extension passes
  the leave-one-lab-out rule is untested.
- How many of the 13 series have ≥3 post-peak points was not checked here. It needs a data inventory.
- No literature value for the half-life of tomato ACO protein or activity was obtained to use as a prior.

## 4. Limitations: identifiability with efflux-only data and sparse literature series

### Takeaway
With efflux only, internal C, kdiff and Km_clim stay confounded (already shown in Stage 3). k_A can
only be identified from series with enough post-peak sampling. Lab protocol differences (attached vs
detached fruit, harvest maturity, temperature) can show up as differences in k_A. Use a shared k_A with
profile likelihood, nested-model testing and the same leave-one-lab-out rule. Do not use per-lab tail
parameters.

### Cited Findings
- Detached vs attached fruit differ in postclimacteric ethylene and ACS regulation. **[verified]** —
  [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579/)
- Detailed tomato models show practical non-identifiability even with omics data. Correlated parameter
  groups had to be fixed, and dimer-binding parameters were unidentifiable. **[verified]** —
  [Nguyen 2025](https://academic.oup.com/jxb/article/76/21/6453/8016400)
- ETHY's ethylene output is highly sensitive to temperature and enzyme rate parameters, so small
  temperature differences between labs matter. **[verified]** —
  [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401/)
- Stage 3 project audit: kdiff and Km_clim are collinear (index 29.7). Ea_clim is not identifiable from
  20-25 C data. Cold-start error is dominated by unknown harvest maturity. — local file
  `results/ailsa_craig_fit/stage3_audit.md`

### Inferences
- Series that end at or near the peak carry no information on k_A. Profile k_A on series with post-peak
  data, and check that the profile is bounded on both sides. A one-sided profile (tau -> 0 allowed) means
  the data cannot reject the parent model.
- Because k_A is nested, a fair comparison is: parent vs +k_A, same folds, same metric, same pre-set rule.
  If it improves warm-start prediction but not cold-start, that is consistent with cold-start error being
  dominated by f_clim,0, which k_A cannot fix.
- Whole-fruit efflux mixes tissues and lumps ACO isoforms. k_A is a lumped "capacity half-life", not a
  measured ACO protein half-life. Call it a transferred or modelling assumption, not a confirmed constant.
- Calibration is not validation. A good in-sample fit of the tail is expected with any decay term. Only
  the leave-one-lab-out result and the untouched locked test sets count.
- Stacking with the empirical template (Stage 4) already captures the asymmetry statistically. A
  mechanistic k_A pool would make that correction interpretable. If it matches stacking performance, it
  is preferable on scientific grounds. If it does not, the template blend remains the stronger predictor.

### Gaps
- Not checked: whether LI20's poor response to "ripe" reflects a fast return to baseline, on-vine sampling
  or a short series. It needs the series data and protocol.
- Literature temperature dependence of the post-climacteric decline (Ea for ACO loss) was not found.
