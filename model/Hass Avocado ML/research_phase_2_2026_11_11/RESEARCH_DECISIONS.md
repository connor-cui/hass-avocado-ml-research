# Hass avocado: next research decisions

Prepared 11 November 2026. This is an internal technical decision record, not an ISEF submission research plan or student-authored abstract.

## What the inspected evidence establishes

The current benchmark has 30 graph-derived Figure 3 means in five barrels from one harvest. All nine Figure 3 barrels supply 55 protocol-eligible points. More points, augmented rows and fitted models do not increase the number of independent harvests. The 140-row source inventory contains Gwanpua Figure 3 (55), Figure 8B (10), Eaks (69) and Mena-Chacón (6). The saved separate Eaks analysis excludes one disputed point and uses 68 observations; this differs intentionally from the 69 source rows.

The saved FINAL_REPORT.md and results/verified tables show equal-barrel MAE in nmol/kg/s:

| Real-only approach | Protocol | Replay |
|---|---:|---:|
| Absolute Linear | 0.231230 | 0.233569 |
| Absolute Ridge | 0.240471 | 0.220200 |
| Absolute quadratic Ridge | 0.240421 | 0.221412 |
| Global scaling, quadratic Ridge | 0.240421 | 0.221412 |
| Shape + predicted amplitude | 0.294170 | 0.285374 |

The unchanged causal-input mechanism scores 0.169642; the capacity-only refit scores 0.160794, while worsening RMSE, bias and the 20 C transfer test. Its average-error gain is exploratory. The best reported ML refinement scores 0.182709, behind the mechanism. The separate within-Eaks fitting experiment is not external testing of a frozen Gwanpua-trained model. Figure 8B has already been viewed and is a same-harvest reanalysis, not a new external holdout.

## Recommendation

Keep the original mechanism as the primary reference. Carry forward a small absolute learner, the mechanism with one training-fitted capacity, and one honest shape/amplitude comparator. Do not start another broad search or a neural network on five barrel groups. The unresolved issue is transfer across harvest, maturity and assay, rather than model capacity. A useful conference contribution would measure which assumptions transfer and when forecasts fail; a negative transfer finding can be scientifically informative.

Normalization is a hypothesis to test, not a remedy for incompatible experiments. Training-only feature scaling helps numerical fitting but does not erase biological or assay differences. Global response scaling is an algebraic control here. Genuine shape learning separates magnitude and trajectory; its held-out amplitude must be predicted from permitted predictors or estimated from an explicitly allowed early prefix. Never use the completed test curve's maximum, mean, peak time, endpoint, or response-dependent time warp. Cool observation windows do not establish true peaks.

For the primary task, use protocol-only predictions with known issue-time inputs. Treat measured outlet gas as a separate replay task. A prefix-initialized task must specify the exact early observations and score only later observations; it must not be compared as if it used the same information as a protocol-only model. Source-based unit conversion uses independently known assay temperature and reference pressure, never a factor chosen to match target curves. Report native-unit external errors as well.

Fit transformations, amplitude models, noise settings, mechanistic calibration and generator parameter ranges inside every fitting partition. Split by source/harvest and whole parent group before any augmentation. Retain a real-only control and unchanged-copy control. Keep every external target real and unaugmented. These practices follow the [scikit-learn leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html); their biological applicability still needs source review.

## External-data triage completed this turn

The connected workbook was found and read directly: [Copy of Ethylene Data](https://docs.google.com/spreadsheets/d/1R8xpLUb3X0igIFSLNQ2OBEA-TSXPhrl0qtp5r-8oZWA/edit). Integrated Data A1:R141 holds the existing 140 Hass records, using two fruit-name variants. Counting only the exact label 'Avocado Hass' would omit Eaks. Do not overwrite original units, the existing 'Std Dev' header, or uncertain source statistics.

1. **Eaks 1978: priority candidate for exploratory transfer.** The [original paper](https://www.avocadosource.com/Journals/ASHS/ASHS_1978_103_PG_576-578.pdf) provides Hass ethylene measurements at 20–40 C. Its methods use individual flow-through chambers, ethylene-scrubbed air, approximately 16 L/h and outlet GC assays. Start compatibility review with its 20 C arm; warmer arms extend outside the existing training temperature range. Numerical points have not been extracted or accepted here. Viewing the published curves during discovery means this should be described as exploratory retrospective transfer, even after model freezing. Reserve a genuinely unopened harvest for confirmation.
2. **Hertog 2003: reject as a direct ethylene-target source.** The [full paper](https://www.avocadosource.com/Journals/Elsevier/phbiotech_2003_29_41-53_Hertog.pdf) studies modified-atmosphere gas exchange/quality. Its discussion of ethylene as a possible volatile does not supply a compatible ethylene time-series target. Do not reinterpret respiration or calculated carbon gaps as measured ethylene.
3. **Ochoa-Ascencio 2009: separate firmness/maturity question.** The [full paper](https://www.avocadosource.com/journals/elsevier/phbiotech_2009_51_67-72_ochoasalvador2009.pdf) models softening and 1-MCP response across orchard batches. Its endpoint cannot directly validate ethylene efflux. Raw record access was not established.
4. **Xavier 2024 / photographic dataset: image-task resource only.** The [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11049431/) links to a [public Mendeley dataset](https://data.mendeley.com/datasets/3xd9n945v8/1). Repository metadata confirms a photographic ripening resource; matched ethylene targets were not established and the payload was not downloaded. Do not attach artificial ethylene labels from ripeness categories.

No newly accepted numerical external targets were found in this pass. The new external_contract.py is an executable intake gate, not a completed scoring adapter. It rejects synthetic targets, source reuse, missing assay fields, target-derived scaling and training overlap. Passing it does not verify the supplied attestations or freeze chronology. Until a compatible adapter and independent data exist, no new external performance claim is supported.

## Conference and ISEF evidence

Use a fixed comparison table, source and assay ledger, held-out predictions, source hashes, model versions, uncertainty assumptions, failure counts and student decision log. Report barrel/harvest counts prominently. Predeclare the primary metric and an improvement threshold grounded in assay or repeat-trace precision. With few independent groups, show groupwise paired effects and ranges; avoid row-level significance claims or narrow bootstrap intervals treating time points as independent.

The [official judging criteria](https://www.societyforscience.org/isef/grand-award/criteria/) emphasize the question, experimental design, execution, independence and understanding. The [current AI rule](https://www.societyforscience.org/isef/international-rules/rules-for-all-projects/) permits AI as an acknowledged resource but requires independent work and student wording, and prohibits AI-written research plans, abstracts, posters and generated citations. The student should read the actual sources and write the submission; keep this implementation advice and its prompts in the assistance log. Verify the applicable fair/year rules with the sponsor. Conference requirements must be checked after choosing a venue; no novelty or eligibility guarantee is made here.

## Work and Sheets coordination

Google Drive/Sheets connector access was verified directly. Local D: files were inspected with the local tools. These are distinct access paths: no Work chat was assumed to see the local drive, and no new chat or message was created. The research inventory is a new tab in the existing connected workbook; candidate leads remain separate from Integrated Data. A future researcher can use that ledger to review sources and return metadata/verified rows. Transfer an explicit exported bundle with source hashes before expecting another environment to reproduce local runs.
