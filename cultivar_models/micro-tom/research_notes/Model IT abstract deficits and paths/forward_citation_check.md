# Forward-citation novelty check for the Model-IT abstract

AI-written (Claude), 2026-12-13. This closes the gap listed at the end of the first section of `novelty_gaps_and_referee_risks.md` ("I did not search forward citations of Gwanpua 2018, Van de Poel 2014 or ETHY systematically"). Nothing was downloaded and no sealed folder was opened. "Not found" below means not found in the sources listed in the next section. It does not mean the work doesn't exist.

## What was searched

Seed papers. Each DOI resolved on the Crossref API to the expected title, journal and year:

| Seed | DOI | Crossref is-referenced-by | OpenAlex cited_by_count |
|---|---|---|---|
| Gwanpua, Qian & East 2018, *Postharvest Biol. Technol.* 136 ('Hass' avocado) | [10.1016/j.postharvbio.2017.10.002](https://doi.org/10.1016/j.postharvbio.2017.10.002) | 30 | 37 |
| Van de Poel et al. 2014, *New Phytologist* 202 (tomato ethylene biosynthesis) | [10.1111/nph.12685](https://doi.org/10.1111/nph.12685) | 39 | 43 |
| Génard & Gouble 2005, *Plant Physiology* 139 (ETHY, peach) | [10.1104/pp.105.063339](https://doi.org/10.1104/pp.105.063339) | 65 | 96 |

Citing papers retrieved and scanned (title plus abstract where one existed):

| Seed | OpenAlex `filter=cites:` | Semantic Scholar `/citations` | Union after de-duplication | Union with an abstract |
|---|---|---|---|---|
| Gwanpua 2018 (W2762835097) | 36 | 31 | 37 | 32 |
| Van de Poel 2014 (W2064572325) | 40 | 35 | 45 | 32 |
| Génard & Gouble 2005 (W1986214382) | 92 | 83 | 103 | 66 |
| All three, distinct records | | | 179 | |

- Crossref does not expose citing-paper lists without membership, so it was used only for counts and DOI checks.
- Google Scholar "cited by" could not be used. The request was redirected to a Google sign-in/bot check, and I did not try to get around it. Scholar usually indexes more citers (theses, conference papers, non-English work) than OpenAlex or Semantic Scholar, so this is the biggest coverage gap.
- Several key full texts are behind paywalls. ScienceDirect and Springer returned 403 errors or login redirects, so for some papers only the title and metadata were seen. These are marked "no abstract" below.
- Citation context was not checked. A paper could reuse a seed model in its methods without saying so in the abstract.
- Direct searches for (b) and (c) used five web searches plus twelve OpenAlex keyword searches. Terms included SITAR fruit, "superimposition by translation and rotation", shape-invariant ripening, functional data/curve registration with fruit ripening, self-modeling ripening, ethylene model leave-one-out, ethylene model with independent laboratories, and cross-cultivar validation of climacteric ethylene models.

## Claim (a): no published transfer of the Gwanpua 2018 model to another species or cultivar, and no test on other laboratories' data

**Verdict: uncertain, leaning supported.** None of the 32 Gwanpua citers with abstracts transfers or tests the 2018 model. Five citers have no abstract available, and one of them could be a counter-example. Check it before submitting.

Papers that come close:
- Ediati, Wonoputri, Bindar, Rosyadi & Kresnowati (2024), "Modelling Ethylene Production in Packaged Tomatoes and Simulating Ethylene Scavenger Addition for Shelf-Life Extension", *Food and Bioprocess Technology*. DOI [10.1007/s11947-024-03693-6](https://doi.org/10.1007/s11947-024-03693-6), verified on Crossref. **This is the main risk.** It models ethylene production in tomato and cites both Gwanpua 2018 and ETHY, but no abstract or full text could be reached. If it adapts the Gwanpua ethylene equations to tomato, then "first transfer to tomato" is false. Packaging-headspace papers usually take a simple production-rate term rather than the full five-state model, but that is my guess, not a reading of the paper. **Action:** get the full text (school library, or ask a librarian) and read its methods before using "first" for tomato.
- Gwanpua, Zhao, Jabbar, Bronlund & East (2022 issue; online 2021), "A model for firmness and low temperature-induced storage breakdown disorder of 'Hayward' kiwifruit in supply chain", *PBT* 185. DOI [10.1016/j.postharvbio.2021.111789](https://doi.org/10.1016/j.postharvbio.2021.111789), verified. Same group, different species. No abstract was available, and the related Massey thesis (Zhao) describes a starch, cell-wall and chilling softening model, not an ethylene-regulated transfer. This is probably not a transfer of the 2018 structure, but that is unverified. Either way it is same-lab work, not an independent-lab test.
- van der Sman, Guo & Pedreschi (2026 issue), "Physics-Informed Neural Network for prediction of post-harvest firmness of avocados", *PBT*. DOI [10.1016/j.postharvbio.2025.113898](https://doi.org/10.1016/j.postharvbio.2025.113898), verified. The abstract says the PINN was "trained on literature datasets from diverse cultivars and countries", with firmness governed by enzymatic cell-wall breakdown. So multi-laboratory avocado data have already been pooled for a physiology-based ripening model. The abstract does not say whether data were held out by source, or whether the Gwanpua 2018 equations were used. It is open access, but the publisher page refused automated access.
- Hernández, ..., Hertog & Pedreschi (2021), Chilean 'Hass' softening model, *PBT* 174. DOI [10.1016/j.postharvbio.2020.111457](https://doi.org/10.1016/j.postharvbio.2020.111457), verified. A simplified mechanistic softening model fitted across 24 batches from different growing regions. It shows cross-origin generality, but it uses one lab's data and is not the Gwanpua model.
- Other citers with no abstract: Xiao & Li 2022, kiwifruit data-driven plus mechanistic fusion ([10.1016/j.compag.2021.106651](https://doi.org/10.1016/j.compag.2021.106651)); Waiyanet, Lei & Wang 2025, ethylene-aware cold-chain network design ([10.1016/j.jclepro.2025.146477](https://doi.org/10.1016/j.jclepro.2025.146477)); and a 2021 'Hass' seed paper in *Plant Foods Hum. Nutr.* The titles suggest these are applications or citations rather than transfers, but this is unverified.
- The remaining citers are about ethylene scavenging, sensing, avocado physiology and packaging, or are reviews. None tests the model on new data.

Safe wording: "To our knowledge (forward citations of Gwanpua et al. 2018 in OpenAlex and Semantic Scholar, December 2026), the model has not previously been transferred to another species or tested on data from other laboratories." Add "including tomato" only after checking Ediati et al. 2024.

## Claim (b): no published test of a mechanistic fruit-ethylene model by leave-one-laboratory-out or on independent laboratories' data

**Verdict: supported for leave-one-laboratory-out; uncertain for the broader "independent data" form.** No study found used leave-one-laboratory-out, or tested the Van de Poel 2014 model or ETHY on another laboratory's data. Several recent mechanistic ethylene models were validated on data from the same group under new conditions: other seasons, orchards, an industry storage site, off-vine fruit, and mutants. A referee could count those as "independent data", so the claim needs narrow wording.

Papers that come close:
- Van de Poel group follow-up (2025), "Gene expression driving ethylene biosynthesis and signaling pathways in ripening tomato fruit: a kinetic modelling approach", *J. Exp. Bot.* DOI [10.1093/jxb/eraf055](https://doi.org/10.1093/jxb/eraf055), verified (published version of the 2024 bioRxiv preprint cited in the earlier notes). Calibrated on on-vine winter and summer fruit and validated on off-vine fruit from the same seasons. This is same-lab validation.
- Integrated ethylene and respiration model of 'Conference' pear (online 2026, *PBT* issue Jan 2027). DOI [10.1016/j.postharvbio.2026.114675](https://doi.org/10.1016/j.postharvbio.2026.114675), verified. Cites Van de Poel 2014. It was "validated using data from a storage experiment ... in both laboratory and industry settings" (R2adj 0.68). This is the closest peer-reviewed case of a mechanistic ethylene model checked outside its calibration lab, though the data come from the same project and it is a pear-specific model.
- Umair (2026), "Receptor-explicit kinetic modelling of ethylene perception and cell wall disassembly predicts softening of 1-MCP-treated kiwifruit across Chinese orchards and supply chains", SSRN preprint. DOI [10.2139/ssrn.7625832](https://doi.org/10.2139/ssrn.7625832), verified. Cites ETHY. "Without re-estimation, the model predicted 2024 fruit from 3 orchards in Shaanxi and Sichuan". This is out-of-season, out-of-orchard prediction for a mechanistic ethylene model. It is not peer reviewed, has a single author, and the data appear to come from one group.
- Gwanpua et al. (2017), 1-MCP apple model, *J. Sci. Food Agric.* DOI [10.1002/jsfa.8244](https://doi.org/10.1002/jsfa.8244), verified. "Validated using an independent dataset", from the same lab.
- Schouten et al. (2018), "Mango Firmness Modeling as Affected by Transport and Ethylene Treatments", *Front. Plant Sci.* DOI [10.3389/fpls.2018.01647](https://doi.org/10.3389/fpls.2018.01647), verified (found by direct search, not as a citer). This is a Tijskens-type model. Parameters from Brazil and Spain 'Keitt' batches were applied to a Puerto Rico batch with only initial values re-estimated ("this kinetic parameter set can be transferred to another batch"). All measurements were made by the Wageningen authors, and only applied ethylene was modelled, not ethylene production.
- Nordey's mango PhD thesis (2014, Univ. Montpellier/CIRAD). DOI [10.70675/4e02f8eazca13z47eeza3edzc1f60c7fec8d](https://doi.org/10.70675/4e02f8eazca13z47eeza3edzc1f60c7fec8d), resolves on Crossref. Cites ETHY and uses "a model simulating ethylene synthesis in the mango", probably an ETHY-type adaptation to another species. That is a transfer within the same research network, not an independent-lab test.
- Šalagovič, Hertog, ..., Van de Poel (2025), onset of climacteric ripening from fruit growth, *PBT*. DOI [10.1016/j.postharvbio.2025.113519](https://doi.org/10.1016/j.postharvbio.2025.113519), verified. No abstract was available. Co-authors from a second institute (Schaffer, Richardson) suggest multi-institution data, but a related Mendeley dataset lists only tomato 'Merlice' from the Leuven group. The validation design is unknown.

Safe wording: "To our knowledge, no mechanistic fruit-ethylene model (including Van de Poel et al. 2014 and ETHY) has been evaluated by leave-one-laboratory-out prediction." Avoid "never tested on independent data". Same-group validations on other seasons, orchards and industry sites exist (pear 2026, kiwifruit preprint 2026).

## Claim (c): no published comparison of a mechanistic fruit-ripening or ethylene model against SITAR or another shape-invariant or functional-data growth-curve comparator

**Verdict: supported (not found in the sources searched).** None of the 179 distinct citing records of the three seeds mentions SITAR, shape-invariant models, functional data analysis, curve registration or spline comparators. In direct searches, every SITAR hit was human growth (or noise), and no fruit, plant or crop application of SITAR turned up. Functional-data and curve-registration searches returned only statistics methods papers.

Papers that come close:
- Xiao & Li (2022), "Fusion of data-driven model and mechanistic model for kiwifruit flesh firmness prediction", *Comput. Electron. Agric.* 193. DOI [10.1016/j.compag.2021.106651](https://doi.org/10.1016/j.compag.2021.106651), verified. It combines or compares a mechanistic firmness model with a data-driven one. That is a data-driven comparator, not a shape-invariant one, and no abstract was available to see the design.
- "A generic scientific machine learning framework for fruit and vegetable quality prediction" (2026 issue, *PBT*). DOI [10.1016/j.postharvbio.2025.114103](https://doi.org/10.1016/j.postharvbio.2025.114103), verified. Compares kinetic, neural and hybrid models for tomato visual quality. Again no shape-invariant comparator.
- Empirical sigmoid or logistic models compared with mechanistic softening models are common in kiwifruit and mango work (found in search results). A referee may say a logistic curve is a growth-curve comparator, so keep the claim tied to "shape-invariant (SITAR)".

Safe wording: "To our knowledge, this is the first comparison of a mechanistic climacteric-ethylene model with a shape-invariant growth-curve model (SITAR)."

## Combined novelty sentence (derived)

"To our knowledge, no previous study has (i) transferred the Gwanpua et al. (2018) avocado model to another species, (ii) evaluated a mechanistic fruit-ethylene model by leave-one-laboratory-out prediction, or (iii) compared one with a shape-invariant (SITAR) growth-curve model." Point (i) depends on checking Ediati et al. 2024. If that paper uses the Gwanpua equations for tomato, change (i) to "transferred ... with leave-one-laboratory-out evaluation" so it does not claim first transfer.

## Open items

1. Read the methods of Ediati et al. 2024 ([10.1007/s11947-024-03693-6](https://doi.org/10.1007/s11947-024-03693-6)) through a library. This decides claim (a) for tomato.
2. Run Google Scholar "cited by" by hand for the three seeds and compare it with the 179-record union, looking especially for theses and conference papers.
3. Optional: read the open-access van der Sman et al. PINN paper ([10.1016/j.postharvbio.2025.113898](https://doi.org/10.1016/j.postharvbio.2025.113898)) to see whether literature datasets were held out by source and whether Gwanpua 2018 data or equations were used.

## Follow-up 2026-12-13: Ediati et al. 2024 (10.1007/s11947-024-03693-6)

Springer redirects to a login page, and Crossref has no abstract, so the model's lineage is still unknown. Crossref
confirms: Food and Bioprocess Technology 18(4):3904-3917 (online 13 Dec 2024), 64 references, including Gwanpua et
al. 2018 (ref 29), ETHY (ref 28) and Sonawane et al. 2024 (package ethylene with a scavenger). The paper studies
packaged tomatoes with ethylene scavengers. **Claim (i), first transfer of the Gwanpua model to another species,
stays blocked until someone with library access reads its methods.** Claims (ii) leave-one-laboratory-out and
(iii) SITAR comparison are unaffected.
