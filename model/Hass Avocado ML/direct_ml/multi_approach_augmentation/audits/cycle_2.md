# Validation cycle 2

2026-11-11T04:08:07.925556-05:00

- Executed 175 tuned approach/task/fold checks. Changing or removing every held-out response leaves predictions unchanged.
- Repeated seeded fits and inner scores match. Every normalized prediction reconstructs as shape times training-predicted scale in physical units.
- Shape models have no held-out barrel in their stored window scales. Predicted scale is positive and constant within each new protocol group.
- Global scaling matches absolute Ridge to numerical precision. GP compression matches both the full posterior mean and standard deviation.
- Critique: a training-window maximum is not a proven biological peak; scale prediction has only three or four training groups. Scores must stay in physical units.
