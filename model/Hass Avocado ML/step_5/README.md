# Step 5 · Data recovery and starting-maturity study

**Decision: keep V0 as the reference and hold V3 at the study-design stage.** The source search did not recover original gas or assay records. Existing baseline data cannot identify a barrel's starting ripening state. V3 and V4 were left untrained.

| File | Use |
| --- | --- |
| [Data recovery and missing records](data_recovery.md) | What is available, where I searched, and which records to ask for first |
| [Draft author request](author_request.txt) | Review and send the request if you choose |
| [Experiment protocol](experiment_protocol.md) | Barrel design, pre-dose measures, assay methods, equipment and sample size |
| [Sampling schedule](sampling_schedule.csv) | Draft assay grid for the pilot |
| [V3 specification and blind-harvest plan](v3_specification.md) | What the start means, model variants, replay versus forecast, and the trial gates |

## Three verification cycles

1. **Source and model.** I matched the local paper to the source copy by SHA-256 and checked its attachment tree. I checked the methods, figure roles, Table 2 and the model equations. The replay verifier passed for 12 barrels, 17 replay variants and 122 marker rows. The eight-state parity check passed all 15 derivative cases. I rechecked the 55 Figure 3 and ten retained Figure 8B entries in the frozen audit. The paper's fitted `f₀` and its estimate SD cannot give the spread across harvests. Its pre-storage quality summaries do not link an observed start to each barrel.
2. **Design and access.** I kept destructive measures on matched fruit outside the chambers and separated barrel, fruit and harvest counts. I checked the assay grid, all workload counts and the power examples. I added the time a baseline result becomes available, because an oven dry-matter value can arrive after the forecast starts. I checked the Eq. 14 gas balance so that the same diffusion flux leaves the fruit and enters the chamber. I kept later outlet data in replay and specified a future test to check that forecast predictions cannot change when post-issue measurements change.
3. **Skeptical review.** I checked the existing sensitivity ranks and challenged the T03 result. The fitted seed, early gas and rates can mimic a start change. That led to a seed-matched control and a requirement to profile the start with the rates. I separated a one-lot blind check from a wider harvest claim, and set a rule for fixing the practical margin from pilot precision before scoring. The report links, count checks and before-and-after hashes passed. All 86 files in the protection check matched, including the original notebook, frozen audit, and Step 1–4 files.

## Final decision

1. **Were original chamber or assay records recovered?** No. The accessible records are figure traces, paper summaries and compiled audit rows. The publisher supplement check and some repository endpoints had access limits.
2. **Can T07 be used?** It remains blocked for a complete replay. The missing input is a verified outlet history from barrel assignment through day 25 for the 5 °C air barrel.
3. **Are existing baseline measures sufficient for V3?** No. The missing link is a reliable pre-dose measure tied to each barrel's later efflux, gas history and harvest. Day-zero efflux can help set internal gas. It does not identify `f₀` by itself.
4. **Can V3 proceed without new lab work?** Only if recovery yields enough linked records. A complete 2017 dataset would support a within-harvest pilot. Testing transfer requires comparable records from independent harvests. A new lab study is needed if those records cannot be recovered.
5. **What is the minimum credible design?** Start with three barrels per dose per harvest at 20 °C and 1 or 10 µL/L. Plan three comparable development harvests and one whole blind harvest. That is 24 barrels and 600 fruit at the proposed loading and companion count. Use a pilot to set the final size. This design gives an initial blind check on one lot.
6. **What would justify a V3 trial?** A reliable pre-dose trait, a start that can be distinguished from gas and rate effects, a repeatable gain over shared-start and fixed-start models on held-out development harvests, and a frozen decision margin before blind scoring.
7. **What would invalidate the trial?** Fitting the test barrel's start to its future curve, using later outlet gas as a forecast input, tuning on the blind harvest, using unmatched baselines, or counting fruit or time points as independent barrels or harvests.
8. **Should V0 remain the reference?** Yes. Its five-barrel replay MAE was 0.165689 nmol/kg/s, compared with 0.171208 for V1 and 0.172769 for V2. [Step 4 comparison](../step_4/README.md)
9. **What is the most practical next action?** Review the author request and ask for the T07 log and linked raw assay and baseline records first. If recovery falls short, use the protocol to approach a postharvest lab for a six-barrel methods pilot. [Draft request](author_request.txt) · [Experiment protocol](experiment_protocol.md)
