# Preserved baseline reproduction

All values are equal-barrel MAE in nmol/kg/s on the original thirty Figure 3 means from T02, T03, T05, T06 and T08, one harvest. The historical replay benchmark reproduces V0 0.1656885879646405, V1 0.1712077183892729 and V2 Ridge 0.17276853202334844. V0 was freshly solved; V1/V2 metrics were recalculated from existing archived prediction files and were not retrained in this reproduction step.

The later causal-history benchmark reproduces V0 0.16964246421784218 and capacity-only refit 0.16079438474161817. In its warm-temperature transfer test, error increases from 0.3369893890886474 to 0.3556269107728416 after refitting. Capacity fits were rerun from training barrels and original chamber histories. Forty Phase 2 named model files reopened successfully with unchanged target-deleted predictions.

These causal and full-history tasks have different permitted forcing and must not be pooled. They are historical development benchmarks, not independent-harvest validation. Exact commands, input hashes, model checks and optimizer trials are preserved in `baseline_reproduction.json`. The protocol was frozen after this successful reproduction and before the new comparisons.
