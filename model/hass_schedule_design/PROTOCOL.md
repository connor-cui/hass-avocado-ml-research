# Which days of ethylene readings are worth taking? Study protocol

Declared before any run of this study. Later changes go in `deviations.md` with the date and the reason, before the
step they affect.

## Question

When during the climacteric does ethylene carry the most information about 'Hass' ripening kinetics, and can a
simulation-trained neural network use this to design a shorter sampling schedule that estimates a batch's ripening
parameters as precisely as the full published schedule?

## What was already known

- The model, the four parameters, the prior and the ten real batches come from earlier studies in
  `model/hass_direct_ml/`. The posteriors of the ten batches from all their readings have been seen before.
- An earlier network with fixed reading days was calibrated on simulations and matched exact fitting on most batches.
- No schedule, information map or masked network has been computed before this file was committed.

## Model

The ethylene part of Gwanpua, Qian and East (2018): fruit gas, the climacteric fraction, and the gas in a ventilated
barrel (their Eq. 14; 100 mL/min, 20 fruit, 9.5 L free volume, 1.7e-4 m3 per fruit). Softening and colour do not feed
back on ethylene in the published equations, so they are left out. Before use, the fast solver here must match the
eight-state model solved with LSODA to within 0.005 on the log scale at every day for 60 random parameter sets.

| Item | Value |
|---|---|
| Unknowns | log Vmax, log kdiff_ref, log kclim_ref, logit of the starting climacteric fraction |
| Prior | independent normal, centred on the published values, SD 1, cut off at 3 SD |
| Reading | log(efflux in nmol/kg/s + 0.01) plus normal noise |
| Noise SD | uniform on 0.1 to 0.5, one value per batch, unknown to the analysis |
| Days | whole days 0 to 25 |
| Conditions | 5, 10, 20 °C, each with an ethylene supply of 0, 1 or 10 µL/L |
| Primary condition | clean air (0 µL/L) at each temperature |

At day 0 the model fixes the efflux, so a day-0 reading can teach nothing. That is a property of the published initial
condition and will be reported as such.

## Exact reference

The posterior for any schedule is computed by weighting 200,000 prior simulations per condition by their likelihood,
with the noise SD integrated out. A batch whose effective sample size falls below 200 is counted and reported. On four
batches the result is checked against Markov chain Monte Carlo.

## Neural network

One mixture density network (8 full-covariance Gaussians, bounded transform, 3 hidden layers of 256) takes the readings,
a mask that says which days were read, the temperature and the supply. It trains on 100,000 separate simulations per
condition with fresh noise and fresh random days in every batch: 1 to 3 readings 40% of the time, 4 to 8 readings 45%,
9 to 26 readings 15%.

## Steps

1. **Information map.** For each condition and each single day, the expected information gain (nats) and how much one
   reading narrows each parameter's 90% interval, over 500 simulated batches. Days are also grouped by the phase each
   batch is in: before the rise, rise, peak, decline. The rise starts when efflux passes 10% of the way from its
   lowest earlier value to its peak, and the peak is every day at 90% of the maximum or more. A batch still climbing on day 25
   has no peak or decline. A batch whose maximum is less than twice its lowest earlier value counts as having no rise and is left
   out of the phase table; the number left out is reported.
2. **Search.** All 2,600 three-day schedules, scored by expected information gain on 400 simulated batches, once with
   the exact reference and once with the network. Longer schedules (4 to 6 readings) are built by adding the
   best next day.
3. **Evaluation.** The chosen schedules and the baselines are compared on 1,000 new batches per condition with the
   exact reference. The network never scores itself.
4. **Baselines.** The published schedule (20 °C: 2, 3, 4, 6, 7, 8; 10 °C: 3, 7, 10, 12, 14; 5 °C: 4, 11, 13, 15, 19,
   21, 25); three evenly spaced days across the published window (20 °C: 2, 5, 8; 10 °C: 3, 8, 14; 5 °C: 4, 14, 25);
   the average random three-day schedule; the three days with the best Fisher information at the published
   parameters; and the same averaged over 200 prior draws, which is the hardest baseline.
5. **Real batches.** For each of the ten published batches, driven by its recorded barrel gas, the three readings
   closest to the recommended days for its temperature and nearest supply are compared with all of its readings.

## What counts as a result

| | Claim | Rule |
|---|---|---|
| H1 | The rise reveals the climacteric rate and the starting fraction | Supported at a temperature if, for both parameters, the rise narrows the interval more than every other phase, with the 95% bootstrap interval of the difference above 0. Supported overall if true at two of three temperatures |
| H2 | In the cold the informative window comes later and lasts longer | Supported if, at 5 °C against 20 °C, the information-weighted mean day is later and more days hold at least 80% of the best single day's information, both with 95% bootstrap intervals above 0 |
| H3 | The diffusion rate stays uncertain | Supported if the best three-day schedule leaves its 90% interval at 80% or more of the prior width at all three temperatures. The same number for readings on all 26 days shows whether any schedule could fix it |
| H4 | Three well-placed readings match the published schedule | Width ratio = geometric mean over the four parameters of (90% width with three readings / 90% width with the published schedule), averaged over batches on the log scale. Supported at a temperature if the 95% upper bound is at most 1.10, rejected if the lower bound is above 1.10, otherwise undecided |
| H5 | The network can do the designing | Supported if (a) its 90% intervals cover the truth 85 to 95% of the time for every parameter on 1,000 new batches with random schedules, and (b) the schedule it picks keeps at least 95% of the information of the exact best schedule in all three primary conditions |

If H4 fails, the smallest number of readings from step 2 that passes the same rule is reported. The network's schedule
against the averaged Fisher schedule is reported with its interval either way, and so is the time each method takes.
The network's medians are also compared with the exact medians on 300 batches; at least 90% within 0.3 was the rule in
the earlier study and is kept as a reference point.

For the real batches the measure is how far the three-reading posterior is from the all-reading posterior
(Kullback-Leibler divergence), ranked among every other set of three readings from the same batch. A mean rank
percentile below 50 favours the recommended days; the p value comes from drawing one random set per batch 100,000 times.

## Sensitivity checks

Prior SD 0.5 in place of 1; noise SD fixed at 0.1 and at 0.5; supplies of 1 and 10 µL/L.

## Limits fixed in advance

- The search assumes the published model is right. A schedule that is best for this model need not be best for real
  fruit, and ten batches from one laboratory cannot settle that.
- The prior is centred on values fitted to nine barrels of the same experiment, eight of which are among these ten
  batches.
- Five of the ten batches have an incomplete barrel-gas record, so their starting gas is an assumption.
- All results are about estimating parameters, not about forecasting shelf life.
