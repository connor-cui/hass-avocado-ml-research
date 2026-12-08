# Blind holdout 2 (Nthai 2017): warm-side cap vs the original factor (8 Dec 2026)

Status: **preregistered, blind, scored once, double AI-audited.**
- Development fit of the cap: `../hass_blind_holdout/dev_warm_cap.*`.
- Protocol `protocol_holdout2.json`, hashed in 99dfe6f.
- Frozen predictions in 61d7e1c.
- Two identical AI transcriptions of the thesis's printed ripening-% tables.
- Score `results/score2.json`; audits in `results/audit_*.md`.
- Deviations: `deviations_holdout2.json` (written before scoring) and `deviations_holdout2_postscore.json`.

**Data.** Nthai ZM (2017), MSc thesis, University of Limpopo (hdl:10386/3955). Hass fruit from one South African farm
were held 28 d at 5.5 °C, then ripened at 16, 21 and 25 °C. The response is days to 50% of fruit ripe (Sinclair ≤ 25),
sampled every 2 days.
- **Source errors.** The thesis prints its 2014 and 2015 tables identically, so only **3 batches** are usable (early,
  mid and late harvest). The mid and late 16 °C rows are also identical.

## Results

| Comparison | Mean log error | Batches won | Verdict |
|---|---|---|---|
| P1, 25 °C: original factor vs warm-side cap | 0.170 vs 0.324 | 3 of 3 | **Original better: the cap is refuted** |
| 25 °C: original vs temperature-blind | 0.170 vs 0.324 | 3 of 3 | original better |
| P2, 16 °C: original vs temperature-blind | 0.265 vs 0.384 | 2 of 3 (needed 3) | **No clear difference: the replication did not pass** |
| 16 °C: original vs Q10 = 2 / fitted Arrhenius | 0.265 vs 0.269 / 0.260 | — | tie |
| 25 °C: original vs Q10 = 2 / fitted Arrhenius | 0.170 vs 0.141 / 0.150 | — | the simple rules are slightly better |

Observed ratios against 21 °C:
- 25 °C: 0.87, 0.74 and 0.58. The original predicted 0.83; the cap predicted 1.00.
- 16 °C: 1.76, 1.51 and 0.84. The original predicted 1.43. The 0.84 is the anomalous late batch, where 16 °C ripened
  faster than 21 °C, on a duplicated source row.

## What this means (audited)
- **The warm-side cap is retired.** It had been fitted largely to the 1964 data's 21-27 °C sampling artefact, and
  the preregistered blind test caught it.
- **The factor's warm side is not identified.** On Hopkirk 1994 the model was too fast (0.935 observed vs 0.77
  predicted). On Nthai it was about right or too slow. There is no consistent bias across data sets; their spread is
  larger than the model's error.
- **The factor does not beat simple temperature rules.** On this data it ties or slightly loses to Q10 = 2 and to an
  Arrhenius rule fitted on the project's own training fruit. It clearly beats ignoring temperature.

**Revised headline (audit B):** Taken unchanged from a published ripening mechanism, a temperature factor predicted
how Hass ripening time changes between about 9 and 25 °C in two blind tests on independent data. It clearly beat a
temperature-blind forecast but did no better than a simple Q10 or fitted Arrhenius rule. Above 20 °C the data sets
disagree too much to say whether it is biased.

**Next test, if any:** daily sampling around 20-25 °C, fruit without long cold storage, more batches.
