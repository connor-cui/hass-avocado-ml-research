# Audit B of blind holdout 3 (Hopkirk et al. 1994, 1992 storage x ripening table)

AI-written (Claude, independent auditor B), 10 Dec 2026. I formed my view from the protocol, code, frozen
predictions, extractions and the paper's own text before reading `README.md` and the post-hoc analysis. No existing
file was changed. My recomputation script is in the appendix. It reads only `frozen_holdout3.npz`,
`extracted3.json`, the two extraction files, holdout 1's `extracted.json` (D2) and `hardest_baseline.json`.

## Short answer

- **The scoring is correct.** Every P1, P2 and coverage/interval-score number in `results/score3.json` reproduces
  to 4 decimals. The decisions also reproduce: P1 "DOES NOT TRANSFER" and P2 "INCONCLUSIVE".
- **The process is sound.** The hashes match, and the git chain on `main` is in the right order: protocol
  `d635dfd` 23:24, then freeze `055fb24` 23:32, then read A `162c151` 23:35, then read B + score `c132210` 23:37.
  The two reads agree exactly on all 10 printed cells.
- **The headline is right but stated too broadly.** In 1992, ripening temperature changed shelf life much less than
  the model says. That holds under any plausible noise level. "No temperature effect" is too strong: a small effect
  is still possible.
- **Two README claims are wrong as written:** the 1991 Q10 range, and "between-season variation larger than any
  model error". Several others need qualifying (details below).
- **The most important pattern is one the README does not draw out.** 25 C is never faster than 20 C, in any 1992
  comparison, in 1991, or in Erickson & Yamashita 1964. The model says it should be about 25% faster every time.

## 1. Independent recomputation

| Quantity | My value | score3.json |
|---|---|---|
| P1 obs 15/20, 18/20, 25/20 | 1.130, 1.180, 1.040 | same |
| M0 central (chamber 0.0) | 1.5041, 1.1570, 0.7658 | same |
| M0 90% union intervals | [1.285, 2.065], [1.093, 1.289], [0.606, 0.867] | same |
| HOPKIRK-1991 (18 C log-linear interp.) | 1.7174, 1.2415, 0.9348 | same |
| FIT-T3 (Ea 63.2 kJ/mol) | 1.5686, 1.1951, 0.6472 | same |
| P1 MAE: M0 / BLIND / Q10=2 / FIT-T3 / H-1991 | 0.2039 / 0.1090 / 0.2123 / 0.2716 / 0.1920 | same |
| P1 MAE: M1 / M3 (their preds re-used, not refitted) | 0.2035 / 0.1993 | same |
| P1 coverage and IS90: M0 / M1 | 1/3, 2.399 / 1/3, 1.375 | same |
| P2 obs (15, 20, 25 C ripening) | 0.912, 0.690, 0.875 | same |
| P2 M0 central | 0.209, 0.289, 0.345 | same |
| P2 MAE M0 / BLIND; direction | 1.091 / 0.199; 3/3 | same; INCONCLUSIVE |
| P2 M0 coverage | **0/3** (not reported in README) | inside = false x3 |

Points the README does not mention:

- **Void S1 rows still carry numbers.** Several S1 rows in `score3.json` have numbers attached even though
  deviation 1 makes them void. They are the ratios against 0.02-day "ripe at transfer" cells: the errors of 5.2,
  4.9 and 5.1, and a spurious **hit** for SL(25|20)/SL(20|20) (abs_err 0.0, "inside" true, from 0.02/0.02). The
  README handles these qualitatively, but the results file does not flag them.
- **One S1 row was validly scored and the README omits it.** For SL(25|15)/SL(20|15), the model says 0.914 and the
  observed ratio is 1.319. The log error is 0.37 and the value falls outside the interval.
- **The P2 interval lower bounds are grid artifacts.** The bounds of about 0.003 come from "ripe at transfer" draws
  at 0.02 d. They do not affect the result, because every observed value lies above the upper bound.
- **About 2% of hold-6 draws are dropped.** 31 of 1,600 draw-cells failed at chamber 0.0. They are excluded from
  the intervals. This is disclosed in `frozen_holdout3.json` but not in the README.
- **Extraction B is not separately committed.** It went into the same commit as the score. Its file time (23:36) is
  still before the score (23:37). This is minor, because the source is a printed table.

## 2. What the 1992 data actually say

**Noise level (inferred; the paper prints no SE).** There are 4 replicates x 22 fruit. The paper's own statistics
bound the standard error of a treatment mean:
- The within-6 C ANOVA is blank, which presumably means not significant. Given the four means, that implies an SE
  above about 0.44 d.
- The 15 C hold group is P < 0.05, with Duncan letters 10.3a, 6.9b, 9.1a. That implies an SE of about 0.38-0.69 d.

So an SE of 0.4-0.8 d per mean is plausible, and the SE of a log ratio is about 0.05-0.11. This is an inference. It
assumes the blank means "not significant" and the usual error degrees of freedom.

**(a) Temperature after the 6 C hold.**
- A log-linear fit to 11.3, 11.8, 10.0 and 10.4 d gives Q10 = 1.12.
- With an SE of 0.4-0.8 d, the 95% range is about 0.9-1.4. The residual-only CI, with only 2 df, is 0.7-1.7.
- The model gives Q10 1.94 over the same range, and 1991 gives 1.84. Both sit at or beyond the edge of even the
  widest range.
- Resampling the 1992 means: M0 would beat BLIND in only 0.4% of draws at SE 0.4 d, 5% at 0.6 d and 11% at 0.8 d.

So "much flatter than the model and than 1991" is robust. "No temperature effect" is not established: an effect up
to Q10 of about 1.3 fits the data. The two non-monotonic steps are within about 1 SE of a difference and mean
nothing: 15 C at 11.3 d vs 18 C at 11.8 d, and 20 C at 10.0 d vs 25 C at 10.4 d.

**(b) The endpoint.** The Methods say each fruit was cut when it was individually judged "fully ripe". Shelf life
is the mean of those per-fruit times over the treatment. It is not the time until the last fruit ripened. The
README's "all fruit fully ripe" wording misreads this.
- "Fully ripe" is 1-2 d past eating-ripe, so the endpoint carries a roughly constant offset compared with the
  model's 15 N endpoint.
- Adding 1-2 d to every model time cuts the M0 P1 MAE only to 0.18-0.17, still worse than BLIND at 0.11. So the
  endpoint mismatch cannot explain the miss.
- The hand-squeeze judgement is subjective. It mainly threatens absolute days and the 25 C cells, where the paper
  reports more uneven ripening.

**(c) 25 C is never faster than 20 C.** In 1992 the pairs are:
- 6 C hold: 10.4 vs 10.0
- 15 C hold: 9.1 vs 6.9, significantly slower at 25 C by the paper's Duncan letters
- 20 C hold: 5.0 vs 5.0
- constant warm temperature from harvest: 25 to 25 took 16.1 d in total, and 20 to 20 took 15.0 d

In 1991 the values were 8.6 vs 9.2. The text says 25 C fruit "softened at the same rate as" 20 C fruit, and 30 C
fruit were slower. In Erickson 1964 (holdout 1, D1), 21, 24 and 27 C are all about 9.9 d. The model predicts a
25/20 ratio of 0.77 (and 0.75 at constant temperature). That is a **systematic error repeated across seasons and
data sets**, not season noise.

**(d) The storage holds.** Total days from harvest to fully ripe range only from 15 to 22 d across all 10 cells.
A simple rate-summation reading fits the 10 cells consistently, to within about 0.1. This is my post-hoc check,
not a test. In that reading, 10 d at 6 C is worth about 5 d at 20 C (relative rate about 0.5). In the model it is
worth 0.8 d (relative rate 0.08: from harvest, 8.04 d at 20 C, against 7.26 d after the hold). The other implied
relative rates are about 0.75-0.9 at 15 C (model 0.59) and about 0.93-1.0 at 25 C.

So the P2/S1 failure is mainly that the model treats a 6 C hold as almost a pause, while these fruit kept
ripening.

The 15 C-hold direction is not solid at every ripening temperature. At 15 C ripening, the paper's
across-storage ANOVA is blank, so 10.3 vs 11.3 d is not significant.

**(e) A slow lot.** From harvest, the fruit took about 15 d at 20 C. The model gives 8.0 d (7.6 d at 0.1 uL/L),
not the README's "about 7". The paper gives no harvest date or dry matter for either season. The only related
statement is that early-season 1991 fruit took longer after storage. So maturity cannot be checked from this
source.

## 3. Is the comparison with 1991 fair?

**As a predictor baseline, yes.** It is the closest like-for-like baseline available:
- same lab, region and cultivar
- same 10 d at 6 C hold
- same assessor method and endpoint
- it was pre-registered, and the 18 C interpolation is a declared choice

There are differences the README does not note:
- 1991 used **3** replicates of 22 fruit, not 4.
- The harvest timing of both lots is unknown.
- 1991 included 30 C, where fruit "failed to soften normally". That cell is correctly unused.

**As evidence for between-season variation, it is fair only for the 15/20 ratio.**
- 15/20: 1991 gives 1.72 and 1992 gives 1.13, a log difference of 0.42. That is about 4-8 SE, so it is real.
- 25/20: the seasons agree (0.93 vs 1.04, a difference of 0.11), and the model misses both in the same direction
  (log error 0.20 in 1991 and 0.31 in 1992).
- The model's 15/20 value of 1.50 sits *between* the two seasons. Its 15/20 error is what between-season spread
  looks like. Its 25/20 error is bias.

## 4. The README's conclusions

**"Does not transfer" (P1): correct under the frozen rule, and robust to plausible noise (section 2a).** Three
pieces of wording need fixing:
- "So did every temperature-aware rule, including the same lab's own 1991 ratios" is wrong or garbled. BLIND beat
  every temperature-aware rule. Among those rules M0 was mid-pack: H-1991 scored 0.192 and M3 0.199, so both
  beat M0's 0.204; M1 tied at 0.2035; Q10=2 at 0.212 and FIT-T3 at 0.272 lost to M0.
- "In 1992 ... implied Q10 about 1.0-1.3" is fine.
- "Same lab ... Q10 about 2.2-2.7 in 1991" is **not supported** by the 1991 numbers. The pairwise Q10 is 2.95 for
  15-20 C and 1.14 for 20-25 C, and the 15-25 C fit gives 1.84.

**"Storage direction right but size about 4x too strong" (P2): the substance is right, but the scale must be
stated.**
- The factor is 4.1x in the fraction of shelf life lost (0.72 vs 0.18).
- It is 3.2x in days lost (17.4 vs 5.4 d) and 6.5x in log ratio.
- "Direction right" carries little information, because almost any ripening model predicts that a warm hold
  shortens later shelf life.
- The informative part, the size of the effect, failed decisively: MAE 1.09 vs 0.20, and 0/3 observed values were
  inside the 90% intervals.
- "Shortened later shelf life in all 3" should read: the point estimates were shorter in all 3, and the difference
  was only clearly significant at 20 C ripening.

**"Between-season variation larger than any model-vs-data error": false as written.**
- It is true only for the 15/20 ratio.
- It is false for 25/20, where the model error is bigger than the season difference.
- It is false for P2, where model errors of 0.87-1.47 are far bigger than 0.42.
- It is false for S1, where the model says ripe at transfer but the fruit needed 5-6 d.

**"One maturity knob cannot explain it": correct, but only for the model's own two knobs.**
- `posthoc_maturity.py` is reported accurately. f0 = 0.169 gives 1.77 for 15/20. The P2 ratios become
  0.35/0.48/0.58, and fruit held at 20-25 C are still ripe at transfer. E0 has no root, and both ends are about
  -2.7 d.
- The claim is limited to the initial climacteric fraction and the initial softening-enzyme share, fitted to one
  cell.
- The reason is structural. No initial-state knob changes the model's very steep slowing between 15 and 6 C
  (relative rate 0.08 vs about 0.5), and none can make 25 C slower than 20 C.
- The README should state that this is the mechanism, rather than "storage dynamics too fast for slow lots".

**"The hierarchical prior (SD 0.25) was too narrow": agreed.** The 1992 slope is about 0.17x the model's
sensitivity.

**"Biggest miss yet" and "fourth data set":** I did not check these against earlier holdouts.

## 5. The most useful next modelling step, and what would be overfitting

**Next step: add one parameter for a high-temperature limit.** Ripening and softening rates would stop increasing
above an optimum temperature, so rate(T) = rate(min(T, T_opt)). A Sharpe-Schoolfield-type deactivation term would
also work, as long as it adds only one free parameter.

This is the only pattern supported by data the model has not already absorbed:
- the 1992 within-season pairs (4/4)
- 1991, both the table and the authors' text
- Erickson 1964 (21-27 C flat, 30-33 C slower)

The physiology is plausible either way: impaired ripening above about 25 C, or uneven ripening delaying "fully
ripe".

Rules for adding it:
- Fit T_opt only on training groups that exclude both Hopkirk seasons.
- Report the 1991/1992 25/20 improvement as **explanatory, not validation**, because all three data sets motivated
  the step.
- Pre-register a new blind test with cells at 25 C or above.
- Honest expectation: even a perfect plateau leaves the 1992 P1 MAE at about 0.115, against BLIND at 0.109. That is
  because the 15 C miss is between-season spread.
- The zero-parameter alternative is to restrict the temperature claim to 20 C and below.

The cold-hold issue (6 C hold worth about 0.5 of a 20 C day) is larger, but it rests on one season and on assuming
rate summation. It needs a second hold x ripening factorial data set before the model changes.

**What would be overfitting:**
- Fitting per-temperature rate multipliers, Ea values, f0 or a "season speed" to the 10 cells of 1992. About 5-6
  rates reproduce the table within noise and predict nothing.
- Modelling the 15 < 18 C step, the 6.9 d dip, or 20 = 25 C after the 20 C hold as features, when each is within
  about 1-2 SE.
- Adding a free season or maturity covariate without a measured predictor. This paper reports no harvest date or
  dry matter, so such a knob can be fitted but never tested.
- Remapping the endpoint (15 N to "fully ripe") after seeing the result.
- Re-scoring holdout 3 with any revised model and calling the result validation.

## Verdict

**The execution and scoring pass.** The hashing, ordering, extraction and arithmetic are all correct and
reproducible. Both frozen-rule decisions are correct.

**The interpretation needs correction before student review.** The data support three claims:
1. The frozen temperature factor did not transfer to the 1992 season (robust to plausible noise).
2. The model's storage-history effect is several times too strong (refuted in magnitude; the frozen label is
   INCONCLUSIVE only because the direction test is weak).
3. 25 C is consistently no faster than 20 C, across seasons and data sets.

The data do not support:
- "no temperature effect" (only "much flatter")
- the 1991 Q10 range
- the blanket "between-season variation > any model error" claim

**Required corrections to README.md:**
1. Replace "1991 Q10 about 2.2-2.7" with Q10 2.95 for 15-20 C, 1.14 for 20-25 C, and 1.84 for the 15-25 C fit.
2. Rewrite "So did every temperature-aware rule ..." as: BLIND beat every rule. H-1991 (0.192) and M3 (0.199)
   narrowly beat M0 (0.204), M1 tied, and Q10=2 and FIT-T3 lost to M0.
3. Restrict "between-season variation larger than any model error" to the 15/20 ratio. State that 25/20 agrees
   across seasons while the model misses both in the same direction, and that P2 and S1 errors are far bigger than
   the season difference.
4. Change "no/barely any temperature effect" to "much flatter (Q10 about 1.1, plausible up to about 1.3-1.4)". Say
   that no SE is printed and that the noise was inferred from the paper's ANOVA and Duncan letters.
5. P2: state the scale of "4x" (fraction lost 4.1x, days 3.2x, log 6.5x), report coverage of 0/3, and say the
   15 C-ripening difference is not significant per the paper. Call the magnitude refuted in plain words.
6. S1: report the valid miss for SL(25|15)/SL(20|15) (0.91 vs 1.32). Note in the README that the 0.02-d S1 rows in
   `score3.json`, including the spurious 0.0 "hit", are void under deviation 1.
7. Change "model's about 7 d" to about 8 d (7.6-8.0). Replace "storage dynamics too fast for slow lots" with:
   the model has almost no ripening progress at 6 C (10 d at 6 C is worth 0.8 d at 20 C, against about 5 d in the
   data under rate summation). Label this a post-hoc reading.
8. Correct "'all fruit fully ripe' endpoint" to the per-fruit mean time to "fully ripe". Answer the student-task
   items from the paper: no harvest date or dry matter is given for either season; 1991 used 3 replicates; in 1992
   the 6 C-to-25 C fruit had more uneven ripening.
9. Add the cross-data-set 25 C plateau (1992, 1991, Erickson 1964) as the main structural finding, and add the
   overfitting guardrails in section 5.
10. State that the post-hoc maturity result covers only the model's f0 and E0 knobs, fitted to one cell.

## Appendix: recomputation script (run with .venv_dl Python)

```python
import json, math
import numpy as np
from scipy import stats
B = "D:/Connor's_Drive/Codex_Editing/model/"; H3 = B + "hass_blind_holdout3/"
z = np.load(H3 + "frozen_holdout3.npz"); ex = json.load(open(H3 + "extracted3.json"))["shelf_life_days"]
def cell(h, t, ch):
    j = [f"{x:g}" for x in z[f"hold{h}_temps"]].index(t)
    return z[f"hold{h}_central_c{ch}"][j, 2], z[f"hold{h}_draws_c{ch}"][:, j, 2]
def mratio(num, den):
    c = cell(*num, "0.0")[0] / cell(*den, "0.0")[0]; lo, hi = [], []
    for ch in ("0.0", "0.1"):
        a, b = cell(*num, ch)[1], cell(*den, ch)[1]; ok = np.isfinite(a) & np.isfinite(b) & (a > 0) & (b > 0)
        r = a[ok] / b[ok]; lo.append(np.quantile(r, .05)); hi.append(np.quantile(r, .95))
    return c, min(lo), max(hi)
s91 = {float(k): v["A"] for k, v in json.load(open(B + "hass_blind_holdout/extracted.json"))["D2"]["days_to_ripe"].items()}
h91 = {T: s91[T] / s91[20.0] for T in s91}; h91[18.0] = math.exp(0.4 * math.log(h91[15.0]))
Ea = json.load(open(B + "hass_blind_holdout/results/hardest_baseline.json"))["fitted_Ea_J_mol"]["FIT-T3"]
arr = lambda T: math.exp(Ea / 8.314462618 * (1 / (T + 273.15) - 1 / 293.15))
IS = lambda y, l, u: math.log(u / l) + 20 * max(math.log(l / y), 0) + 20 * max(math.log(y / u), 0)
for t in ("15", "18", "25"):                      # P1
    o = ex["6"][t] / ex["6"]["20"]; c, lo, hi = mratio(("6", t), ("6", "20")); T = float(t)
    print(t, o, c, lo, hi, {k: abs(math.log(o / v)) for k, v in
          dict(M0=c, BLIND=1, Q10=2 ** ((20 - T) / 10), FIT=arr(T), H91=h91[T]).items()}, IS(o, lo, hi))
for t in ("15", "20", "25"):                      # P2
    o = ex["15"][t] / ex["6"][t]; c, lo, hi = mratio(("15", t), ("6", t)); print(t, o, c, lo, hi, abs(math.log(o / c)), abs(math.log(o)))
T = np.array([15, 18, 20, 25.]); print(stats.linregress(T, np.log([11.3, 11.8, 10.0, 10.4])))   # 1992 slope
```
(The full version with the noise inference, resampling and rate-summation check was run from a scratch folder;
the outputs quoted above come from it. M1/M3 predictions and intervals were taken from `score3.json`, not refitted.)
