# Where machine learning helps the Hass ethylene model: an exhaustive benchmark

16 November 2026. Code: `model/Hass_Avocado_ML_End_to_End_2026_11_15/src/hass_e2e/ml_benchmark*.py` and
`eaks_5c_test.py`. Results: `model/Hass_Avocado_ML_End_to_End_2026_11_15/results/ml_benchmark/`.
Research notes: `research_notes/Exhaustive ML benchmark Hass/` (benchmarking rules; Eaks 1983 physiology).

## Bottom line

* **At constant temperature (Gwanpua Fig. 3, 9 barrels), no ML combination beats the mechanism.** Of 576 fairly
  tested configurations, none improves on the Gwanpua ODE refitted inside each fold (0.163 nmol/kg/s). The
  fairest ML procedure scores 0.204. The mechanism is already the right model here. Its useful companion is the
  Bayesian barrel update from the earlier work: with 2 early measurements, error falls from 0.242 to 0.200.
* **After cold storage (Eaks 1983), ML adds something the mechanism lacks.** The published ODE has no
  chilling-injury pathway. After 4–6 weeks at 0–5 °C it predicts a normal, delayed climacteric, while the fruit
  actually gave a small transient and then suppressed ethylene. Boosted trees that take the mechanism's
  simulation as inputs learn this pattern.
* **The test that counts:** Eaks also measured fruit stored at **5 °C**, a temperature absent from the training
  data. I digitised those 3 series after the benchmark was finished, declared the candidates in writing, and
  then scored them. Every pre-declared ML candidate beat the mechanism on all 3 series:

| Candidate (trained on the 7 Eaks 0/10/20 °C series only) | 2 wk 5 °C | 4 wk 5 °C | 6 wk 5 °C | Mean (µL/kg/h) |
|---|---|---|---|---|
| Mechanism (published parameters, fitted scale) | 55.9 | 45.1 | 37.9 | 46.3 |
| Honest automatic selection (picked gradient boosting, mechanism-as-feature, physiology features) | 51.4 | 20.0 | 16.7 | 29.4 |
| Best XGBoost configuration (xgboost, mechanism-as-feature, physiology features) | 46.5 | 15.6 | 14.7 | **25.6** |
| Top-5 ensemble | 52.5 | 18.5 | 14.7 | 28.6 |

  That is a 37–45 % lower error on a condition the models never saw. Three limits apply. There are only 3
  series, so p cannot fall below 0.25. The values are read from a figure (±15 µL/kg/h). And all the series come
  from the same study and orchard, so this is not an independent-harvest validation.

**Recommended use of ML in this project:** a shallow gradient-boosted tree model (XGBoost or gradient boosting,
depth 2–3, learning rate 0.05) placed *after* the mechanism. Its inputs are the mechanism's simulated log
ethylene efflux, internal ethylene and climacteric fraction, plus storage temperature, storage weeks, day at
20 °C, Arrhenius thermal time and chilling dose (weeks at ≤ 5 °C). It is trained on real data only, with its
predictions bounded by 1.5 × the training maximum. Use it as a data-driven chilling-injury correction for fruit
coming out of cold storage. At constant ripening temperatures, use the mechanism, adding the Bayesian barrel
update when early points exist.

## Data (the clean Hass rows of the original Google Sheets compilation)

| Set | Rows | Groups (validation units) | What varies | Units |
|---|---|---|---|---|
| G55: Gwanpua 2018 Fig. 3 | 55 | 9 barrels: 5/10/20 °C × air/1/10 µL/L | temperature, applied ethylene | nmol/kg/s |
| E69: Eaks 1983 Figs. 4 and 6 | 69 | 7 series: 2/4/6 wk at 0 or 10 °C, then 20 °C; direct 20 °C control | storage temperature and duration | µL/kg/h |
| Untouched: Eaks 1983 Fig. 5 | 36 | 3 series: 2/4/6 wk at 5 °C, then 20 °C | never used for training or selection | µL/kg/h |

The two sets are never pooled. Each keeps its own units and clock, and no tomato data is involved anywhere.

## What was tested

Every combination of the following, each scored by leave-one-group-out with every fitted step (scalers,
mechanism refits, scale factors, synthetic data, hyperparameters) inside the training groups and tuned by an
inner leave-one-group-out:

* **24 model families**, 52 hyperparameter settings: OLS; ridge (quadratic, cubic); lasso; elastic net;
  Bayesian ridge; Huber; PLS; kernel ridge; SVR; Gaussian processes (RBF, Matérn, rational quadratic); kNN;
  decision tree; random forest; extra trees; gradient boosting; histogram gradient boosting; AdaBoost; XGBoost;
  three MLPs (16; 32-32; 64-64-64).
* **6 placements of ML relative to the mechanism:** pure ML (raw or log target); mechanism-as-feature (raw or
  log target); additive residual on the mechanism; multiplicative (log-residual) correction.
* **Feature sets:** conditions only; plus Arrhenius thermal time; plus chilling dose (round 2, Eaks only).
* **Synthetic data:** none; Gaussian 5 % ×8 (negative control); mechanistic scenarios (±10 % Vmax, kclim).
  Synthetic rows come only from training groups and carry 50 % of their parent's weight.
* **Multiple models:** inner-ranked ensembles of the top 1, 2, 3, 5, 10, 25, 50 and 100 configurations.

That gives 576 configurations per G55 fold and 720 per E69 fold (round 2), about 380,000 model fits across
the two rounds and the untouched test.

## Results by question

**Does ML in general help?** Not as a blanket procedure. When the best configuration is chosen fairly inside each
fold, ML is worse than the mechanism on G55 (0.204 vs 0.163) and slightly worse on E69 (43.9 vs 41.4).
None of the 6 pre-declared confirmatory comparisons is significant (Holm). The best leaderboard entries look
much better (0.138; 24.4), but most of that is selection luck: fairly chosen, the same search gives 0.204 and
43.9. That gap (0.066 and 19.5) is the winner's curse.

**Where should ML plug in?** On E69, mechanism-as-feature with a log target is the strongest placement
(34.8, 0.84× the mechanism). Additive and multiplicative residuals are weaker (47.4 and 52.3), and pure ML
without the mechanism is worst (61.9). On G55, no placement beats the mechanism. The additive residual comes
closest (0.170) because it is barely used: the median correction is 11 % of the prediction.

**Which model family?** On E69, boosted trees dominate: the six best leaderboard entries are all gradient
boosting, histogram boosting or XGBoost with the mechanism as a feature. Restricted to XGBoost, fair selection
gives 26.3 (5 of 7 series better than the mechanism; sign-flip p = 0.17; posterior probability of a real gain
0.77). The untouched 5 °C test later confirmed this family. On G55, the Bayesian ridge residual ties the
mechanism (0.161 vs 0.163; posterior 0.96 that the difference is within ±10 %). Deep MLPs, cubic polynomials
and PLS were unstable everywhere.

**How many models?** Averaging more configurations does not help. On E69 the top-3 to top-5 ensembles are
mildly better than the mechanism (0.92–0.94×). Larger ensembles drift back towards, or past, the mechanism's
error. On G55 every ensemble size is worse than the mechanism.

**Does synthetic data help?** Gaussian noise copies never help, as expected, since they add no information.
Mechanistic scenario copies help a little at constant temperature, but they pull the model back towards the
mechanism's wrong shape after cold storage.

**How much does the result rely on each piece?** The gains depend on the mechanism's outputs being fed in as
features: removing them (pure ML) costs about 50 % accuracy on E69. Thermal time and chilling dose matter only
together with the mechanism features. The leaderboard winner used chilling dose, and the 5 °C test selected the
chilling-dose variant in every case. In the winning configurations, the ML part changes the mechanism's
prediction by a median 50–120 %: after cold storage it reshapes the curve rather than nudging it.

**Refinement round (declared before running, `results/ml_benchmark/ROUND2_DECLARATION.md`).** Round 1 found that
log-target and polynomial models extrapolate to absurd peaks (E69 ensembles up to about 6000 µL/kg/h). Round 2
adds a training-only bound of 1.5 × the maximum training target, the chilling-dose feature, and a conservative
selection rule. The bound removed the blow-ups (the top-100 ensemble went from 148× to 1.08× the mechanism's
error). The conservative rule made no difference, because inner scores always favoured ML by more than 10 %,
which is itself a warning that inner scores are optimistic with 6–8 training groups.

## Limits

* Group counts (9, 7, 3) make strong statistical claims impossible. Treat the 5 °C test as encouraging
  evidence, not proof.
* All Eaks values are figure readings, all from one study. The decisive next test is a new cold-storage
  experiment (for example 3–5 weeks at 2–5 °C, then 20 °C) predicted by the frozen model before the data is opened.
  The project's external-validation interface already enforces freeze-before-access.
* The Eaks mechanism baseline uses the published parameters with one fitted scale. A mechanism with an
  explicit chilling-damage state might close the gap. That would add a new biological pathway, and the 5 °C
  result is the kind of evidence that would justify proposing one.

## Methods references

Cawley & Talbot 2010 (JMLR 11:2079) on selection bias in model selection. Varma & Simon 2006 (BMC
Bioinformatics 7:91) on nested CV. Bates, Hastie & Tibshirani 2023 (JASA) on what CV estimates.
Benavoli et al. 2017 (JMLR 18:77) on the Bayesian correlated t-test and ROPE. Hooker, Mentch & Zhou 2021
(Stat. Comput. 31:82) on refit ablation over permutation importance. Eaks 1983 (HortScience 18:235) for the
data and the physiology. Gwanpua, Qian & East 2018 (Postharvest Biol. Technol., doi:10.1016/j.postharvbio.2017.10.002)
for the mechanism.

## Follow-up (17 Nov 2026): is the cold-storage gain luck?

Pass/fail criteria were written before running (`results/ml_benchmark/LUCK_CHECK_DECLARATION.md` in the project
folder). Full interpretation: `results/ml_benchmark/luck_checks/INTERPRETATION.md`.

**It is not luck.**
* **Labels matter:** shuffling the storage conditions across the 7 training curves (all 5040 orderings) makes the
  model worse in 99.1 % of cases (p = 0.009).
* **Stable:** all 100 random seeds, all 60 hyperparameter settings and every one of 5100 digitisation-noise draws
  still beat the mechanism.
* **It beats stronger physical baselines:** a refitted mechanism scored 32.8 and a refitted mechanism with a
  chilling-damage term 30.9, against 25.6 for ML.

**But it works for a different reason than expected.** The chilling-dose feature contributes nothing. The trees
place 0–10 °C storage by Arrhenius thermal time and storage weeks, and they learned one robust empirical rule:
after 4–6 weeks at 0 °C or at 10 °C, Hass fruit gives no normal climacteric at 20 °C (chilling injury at 0 °C;
ripening already finished at 10 °C). Because the rule holds at both ends of the range, it transfers to 5 °C.
The mechanism misses it because storage in the model only delays the climacteric. The model has not learned
chilling injury as its own process, its fine structure is jagged (3 physical sanity violations; wobbles between
7 and 9 °C), and gains on the 2-week series, where 0 °C and 10 °C behave differently, are modest.

**Other applications tested:**
* A chilling-damage term on the mechanism is sensible and interpretable (LOGO 30–32 vs 41), but its threshold
  temperature cannot be identified from 0/10 °C data.
* A sparse (lasso) equation for the correction fits well in LOGO (31.2) but fails badly at 5 °C (98.7). Rejected.
* Forecasting the rest of a curve from its first 2–3 days: ML alone is best (22.6–25.9 vs 43–51 for the
  mechanism). Rescaling either model with a Bayesian update from those early points made forecasts worse for
  cold-stored fruit, because the early transients mislead the scale. Rejected for stored fruit; it remains useful
  for constant-temperature barrels.

**Revised recommendation:** use the ML correction for fruit stored 4 weeks or more at 0–10 °C, where the learned
rule is well supported. Treat its predictions for short storage, and its exact curve shape, as rough. The
experiment that would teach the model chilling injury itself is storage at 2–5 °C for 3–6 weeks, with firmness or
ripening measured as well as ethylene, so that "ripened in storage" and "chill-injured" can be told apart.
