# Clarifications and deviations

Written before any run (26 Dec 2026):

- **Inner draws in the search.** The 2,600-schedule search uses the first 40,000 of the 200,000 reference simulations to
  save time. Every number that is reported comes from the evaluation step, which uses all 200,000.
- **Which schedule goes to the real batches.** The network's choice is the primary one, because the question is whether
  the network can do the designing. The exact method's choice is reported next to it.
- **Ties.** If two sets of three readings are equally close to the recommended days, their ranks are averaged.
- **Fisher information.** Noise SD 0.3 (the middle of its range), with the prior added as information, so the score is
  log det(I + J'J / 0.3^2) for the chosen days.
- **Single-schedule comparisons with the network** use 300 batches spread over the nine conditions, each with a random
  schedule of 3 to 7 days.
- **H4** is judged on the network's three days; the exact method's three days are reported beside them. H3 uses the exact
  method's best three days. The number of readings needed is read from the schedules grown with the exact method.
- **Bootstrap.** 2,000 resamples of the simulated batches.
- **Optimiser.** The network trains with a written-out Adam (same settings: step 0.001, cosine decay, gradient norm
  clipped at 5) because an antivirus lock on this computer stops PyTorch's optimiser module from loading. It reaches the
  least-squares solution on a small regression test.
- **Faster code, 26 Dec 2026, 08:11.** The first run was stopped after one map condition (not looked at) and one training
  epoch. The exact posterior now works in single precision with binned quantiles (largest change on seven test cases:
  0.000002 nats, 0.0016 in a quantile), and the network describes each Gaussian by its precision instead of its
  covariance, which is the same family. Everything is recomputed with the new code.
