# ML positioning check: two Postharvest Biology and Technology papers

Checked 2026-12-13 against Crossref (`api.crossref.org/works`, filtered by
ScienceDirect PII and by article number) and OpenAlex (`api.openalex.org/works/doi:...`,
which also gives the abstract and author affiliations). No login, no downloads.
I did not open the publisher full text, so anything beyond the abstract is not checked.

## 1. PINN for avocado firmness

- **Title:** Physics-Informed Neural Network for prediction of post-harvest firmness of avocados
- **Authors (3):** R.G.M. van der Sman, X. Guo, R. Pedreschi
  (OpenAlex affiliations: van der Sman and Guo at Wageningen University & Research;
  Pedreschi at Pontificia Universidad Católica de Valparaíso)
- **Journal:** Postharvest Biology and Technology, **vol. 231**, article **113898**
- **Year:** online 16 Sep 2025; issue dated January 2026 (Crossref `published-print` 2026-01).
  Cite as 2026 (issue year) or 2025 (online year). Elsevier's own style uses the volume year, so **2026**.
- **DOI:** 10.1016/j.postharvbio.2025.113898
- **PII check:** Crossref `alternative-id` S0925521425005101 resolves to this DOI, so this is the paper the PII refers to.
- **Open access:** CC BY 4.0. A repository copy is listed at edepot.wur.nl/701818.
- **What it models (abstract):** PINNs for avocado firmness loss during ripening, framed as
  enzymatic cell-wall breakdown with rates scaled by metabolic rate. The networks are trained on
  literature datasets covering several cultivars and countries under constant storage, and then
  extended to dynamic storage with a time/temperature/gas-conditions superposition principle.
  Orchard, climate and harvest-time differences are put into the initial pre-climacteric state.
- **Transfer testing:** The abstract describes pooling across studies and extending to changing
  temperature and gas regimes. It does **not** say whether whole studies or temperature regimes
  were held out and scored. "Tests cross-study transfer" is therefore **not verified** from the
  abstract. "Multi-study, extends to dynamic storage" is safe to say.

## 2. WUR scientific machine learning framework

- **Title:** A generic scientific machine learning framework for fruit and vegetable quality prediction
- **Authors (8):** Xuezhen Guo, Charlotte J. Harbers, Hannelore E.J.M. Heuer, Qianxixi Min,
  Ying Liu, Ernst J. Woltering, Leo F.M. Marcelis, Ruud G.M. van der Sman
  (all Wageningen University & Research; Min also at the Amsterdam Institute for Advanced Metropolitan Solutions)
- **Journal:** Postharvest Biology and Technology, **vol. 234**, article **114103**
- **Year:** online 1 Dec 2025; issue dated April 2026. Cite as **2026** (volume year).
- **DOI:** 10.1016/j.postharvbio.**2025**.114103. The DOI contains 2025, not 2026. Do not "correct" it to 2026.
- **PII:** S092552142500715X
- **Repository page:** research.wur.nl/en/publications/a-generic-scientific-machine-learning-framework-for-fruit-and-veg
- **What it models (abstract):** A conceptual SciML framework that combines kinetic domain knowledge
  with neural networks for fruit and vegetable quality, plus a decision tree for picking a model type.
  Proof of concept is on synthetic quality-decay data (kinetic knowledge in the network improved
  accuracy and extrapolation in time), followed by one real case: overall visual quality of greenhouse tomatoes.
- **Transfer testing:** The extrapolation tested is **temporal** (predicting later in time).
  The abstract does not mention transfer across studies, temperatures or storage regimes, and
  it is not about avocado or ripening specifically (it is general F&V quality, with a tomato case).

## Safe wording for one clause

Both papers are by the same Wageningen group (van der Sman and Guo are on both). A clause that stays
within what the abstracts support:

> ...building on recent physics-informed and scientific machine learning models for postharvest
> quality (van der Sman et al., 2026; Guo et al., 2026), which pool literature data or extrapolate
> in time but, from their abstracts, do not report held-out cross-study or cross-temperature scoring.

The last part is a claim about what the abstracts say. If the abstract needs a stronger "untested"
claim, someone should read the full text of paper 1 first (it is open access), because its
dynamic-storage section may include a held-out comparison that the abstract does not mention.
