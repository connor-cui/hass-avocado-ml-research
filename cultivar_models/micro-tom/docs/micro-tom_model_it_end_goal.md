# Micro-Tom and the Model-IT 2027 abstracts: end goal (2026-12-13)

AI-written (Claude) at the student's request. The abstracts themselves are the student's to write and submit; this
file defines what results the Micro-Tom arm should deliver for them.

## End goal

By the abstract deadline (15 December 2026), the Micro-Tom arm should give the student results that support either a
stand-alone Micro-Tom abstract or a strengthening paragraph in abstract A (Ailsa Craig). The results must be:

1. **Novel, to our knowledge:** each "first" claim is checked against a literature search and worded "to our
   knowledge".
2. **Defensible:** every number reproduces from committed files. Two independent critiques find nothing blocking.
   Post hoc and exploratory results are labelled as such. The development / external-test split is never blurred.
3. **Useful to horticulture:** the result says something a postharvest modeller can act on. Examples: which part of
   a transferred ethylene model limits forecasts in a new laboratory, or what minimum measurement would fix it.
4. **On time and within the frozen protocol:** the external test stays hash-locked until its fixed scoring date
   (1 June 2027, protocol v1.0 section 11, item 8). That date falls before the full-paper deadline (31 July 2027), so
   an abstract can describe the locked test as scheduled without reporting it.

"Glorified" here means the strongest framing these results honestly support. It does not mean inflated claims:
reviewers check the full paper, and the Model-IT community values reported failures (project memory, 2026-12-12).

## What exists now (development data only)

- A Micro-Tom data set digitised by two independent AI passes (not human, not blind in the human sense): 10
  development series (9 enter the fit, 7 are scored, 1 is descriptive) and 8 hash-locked test series, all with
  agreeing passes.
- An official development fit that passes identifiability checks.
- A leave-one-lab-out result against a SITAR comparator. The model package fails the decision rule: 1 tie, 2 losses.
- Diagnostics:
  - the forecast peak is too flat on both sides;
  - onset timing is a large share of the error in two of three labs;
  - the cold-start pooling rule moves scores more than any model change;
  - intervals under-cover. Two different constructions give 0.76 (pooled parameter bootstrap, all points) and 0.61
    (lab mean, onset-interval run with the gap fixed); never quote them as the same number.
- Exploratory repairs E1 and E3 did not help.

## Deficits to close (to be refined by the deep research in `research_notes/Model IT abstract deficits and paths/`)

1. There is no positive Micro-Tom headline yet; the main development result is a loss.
2. Only 7 scored series from 3 held-out labs, so there is no inferential power.
3. The novelty of the diagnostic findings (timing vs form, onset as the bottleneck) has not been checked against the
   literature.
4. There is no measure of what information would fix the onset (for example, one measurement at harvest).
5. Probabilistic skill (calibration, CRPS) has not been compared fairly between the model and SITAR.
