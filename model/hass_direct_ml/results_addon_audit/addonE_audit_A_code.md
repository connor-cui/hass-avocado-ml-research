# Add-on E: AI audit A (code), 8 Dec 2026

Claude subagent; read-only, with decisions recomputed from the saved JSON.

**Verdict: CLEAN.** There is no leakage and no bug that changes a result. "Primary not met" is correct.

- **Hashes and timing.** The hashes match: code and protocol at 04:24:12, hash stamp at 04:24:20, results at 04:26:31.
- **Fidelity.**
  - E1 re-estimates theta[3] (logit fclim0); E3 re-estimates theta[0] (log V_max).
  - The objective is exactly SSR/(2·0.3²) + (x − shared)²/(2·1²).
  - Bounds, starts, k values, the REST < 2 drop (only T11 at k = 3), the units and the primary rule all match the protocol.
- **Leakage.** None. The update uses only the first readings. The shared fit excludes the held-out barrel. Days are
  sorted, so the first/rest split is by day.
- **Minor issues:**
  - Starts are clipped into the bounds (undocumented; active for T01).
  - The protocol's penalty wording says "fclim0" where it means logit fclim0.
  - A failed simulation falls back to a residual of 10/σ; this never occurred.
  - The "relation to temperature" secondary was not computed. The data are saved, so it can be done post hoc.
- **T08 shift about 0.** This is genuine, not a stuck optimizer: the day-4 and day-11 residuals pull in opposite directions.
- **Interpretation cautions.**
  - E1 vs E2 "significance" only shows that a level shift hurts, since E2 is worse than E0 at every k.
  - E3 (V_max) has the lowest k = 2 mean (0.674) but is a secondary arm. It must not be promoted: its difference from
    E1 is not significant (p = 0.20), and it is worse than E0 at k = 1 and k = 3.
