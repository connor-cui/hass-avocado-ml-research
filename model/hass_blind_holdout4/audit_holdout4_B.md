# Audit B, holdout 4: statistical inference. AI-written (Claude), 11 Dec 2026. Independent of audit A (not read).

Scope: inference only. I read the protocol, deviations, scorer, frozen json/npz, extracted4.json, score4.json, README, and holdout 3's README and audit B. Scratch scripts are outside the repo; nothing existing was edited. The scorer's numbers reproduce exactly (P1 0.277/7, 0.544/9, 1.591/9; P2 0.345/6, 0.720/8, 0.825/8; matched-cell table in the README also reproduces).

Noise reference used below. The paper prints no SE. Duncan letters within each week (r_p for df 15) bound the SE of a cell mean: wk2 0.10-0.17 d, wk3 0.13-0.22, wk4 0.22-0.31, wk5 0.17-0.25. That is about 0.02-0.07 per log ratio. An additive temperature + week fit to log SL at 2-6 C leaves a residual SD of 0.054 (week effects +0.05, -0.05, +0.04, -0.04). That points to session-level noise above the Duncan bound.

## Issues

**1. CRITICAL: "P1 ADEQUATE" and "P2 ADEQUATE" are artefacts of unequal cell sets. They are not evidence.**
- One observed number, 0.1 d at 10 C x 5 wk, makes up 78% of BLIND's summed P1 error (3.83 of 4.89) and 71% of its P2 error (4.09 of 5.76). The model is excused from that cell, and also from 10 C x 4 wk, where it fails.
- On matched cells BLIND wins: P1 0.100 vs 0.277, P2 0.152 vs 0.345.
- The protocol's own rule gives the same result without any post-hoc matching. Under that rule a value <= 0.1 d means "ripe at transfer". Apply it to the observations too (0.1 d qualifies), so 10 C x 5 wk is undefined for everyone:
  - P1: M0 0.277 (n=7), BLIND 0.133 (n=8), EMP 1.617 → NOT ADEQUATE.
  - P2: M0 0.345 (n=6), BLIND 0.238 (n=7), EMP 0.358 → NOT ADEQUATE.
- Fix: keep the hashed labels on record, but mark them "invalid comparison (unequal n)". The headline should be "NOT ADEQUATE on matched cells". Future scorers should refuse to compare MAEs over different cell sets. Holdout 3's audit B (10 Dec 23:47) had already flagged 0.02-d ratio cells. The holdout 4 scorer, hashed 11 Dec 00:24, then excused only the model.

**2. MAJOR: how to handle "ripe at removal" cells. The P1 conclusion holds under every option; the P2 conclusion does not.**

| handling (all cells) | P1 M0 / BLIND / EMP | P2 M0 / BLIND / EMP |
|---|---|---|
| scorer (M0 drops 2 cells) | 0.277 / 0.544 / 1.591 | 0.345 / 0.720 / 0.825 |
| matched (drop 10C 4,5 wk for all) | 0.277 / 0.100 / 1.550 | 0.345 / 0.152 / 0.408 |
| symmetric <= 0.1 d rule (issue 1) | 0.277 / 0.133 / 1.617 | 0.345 / 0.238 / 0.358 |
| floor 0.1 d on obs and preds | 0.606 / 0.544 / 1.591 | 0.691 / 0.720 / 0.825 |
| floor 0.25 d | 0.504 / 0.442 / 1.489 | 0.577 / 0.605 / 0.711 |
| floor 0.5 d | 0.427 / 0.365 / 1.462 | 0.490 / 0.519 / 0.624 |
| floor 1.0 d | 0.350 / 0.288 / 1.231 | 0.403 / 0.432 / 0.624 |
| model's raw 0.02 d (no floor) | 0.963 / 0.544 / 1.591 | 1.064 / 0.720 / 0.825 |

- **Categorical "ripe at removal?" for 10 C x 4/5 wk** (observed: no, yes). M0 says yes/yes, BLIND no/no, and EMP yes/yes (its 0.5 d floor). Each gets 1 of 2: a tie.
- **P1:** BLIND wins under every handling, by 0.06-0.18.
- **P2:** the winner depends on the handling. Under the floors M0 wins by about 0.03, only because the floored 10 C x 5 wk cell is a model hit and a BLIND miss. The size of that error is set by the arbitrary floor: changing 0.1 d to 0.3 d moves the log value by 1.1. Log error does not work near zero.
- **Recommended handling:**
  - Score log error only where the observation and every prediction exceed 0.1 d. This is the matched or symmetric-rule row.
  - Score ripe-at-removal as a separate categorical tally (here a tie).
  - Report floors only as sensitivity.
- **README error:** "counting the two dropped 10 C cells would make the model look worse still" is half wrong. 10 C x 5 wk is a model hit and BLIND's worst miss. At a 0.5 d floor the P1 gap shrinks from 0.177 to 0.062, and P2 reverses (-0.029).

**3. MAJOR: the matched BLIND win rests on two specific misses, not on broad failure.**
- **Leave one out:** dropping only 10 C x 3 wk shrinks the gap to 0.020 (P1) and 0.028 (P2), with BLIND still ahead.
- **4-6 C cells only:** P1 0.118 vs 0.098, P2 0.170 vs 0.055.
- **Resampling** the observed log means (per-cell SD 0.03-0.076) gives P(M0 < BLIND) as follows:
  - P1 at 4-6 C: 0.12-0.34. The two are indistinguishable.
  - P2 4C/6C: 0.001-0.09. BLIND is genuinely better.
  - Matched cells including 10 C x 3 wk: about 0.
- **The two misses are real:**
  - 10 C x 3 wk: model 1.22 d, observed 4.1 d.
  - At 6 C the model's shelf life declines (7.0 → 5.34 d) while 4 C stays flat. That is the 4C/6C drift of 1.11 → 1.43 against an observed 0.99-1.08, about 4-7 SE.
- **Dropping any one observed cell** (and every ratio that uses it) leaves pooled matched M0 at 0.13-0.44 against BLIND at 0.10-0.14. M0 is never ahead.

**4. MAJOR: the cells depend on each other heavily, so P1 and P2 are not two confirmations.**
- **Shared denominators:**
  - The 17 P1+P2 ratios come from 12 observed means, so there are at most 11 independent contrasts.
  - Within P1, the 3 ratios for each temperature share SL(T,2wk): correlation about 0.5, n_eff about 4.5 of 9.
  - P2 pairs share SL(6,w): n_eff about 5.3 of 8.
  - SL(6,2wk) enters 5 ratios. SL(6,3-5wk) are P1 numerators and P2 denominators.
- **Shared misses:**
  - The model's 6 C decline drives 6 of the 13 matched scored cells (P1 6C x3, P2 4C/6C x3).
  - The 10 C x 3 wk miss appears in both families.
  - The 0.1 d cell appears in both of BLIND's families.
  - The low week-3 row (0, 4 and 6 C all dip; week effect -0.05) inflates every 3-wk P1 ratio error but cancels in P2.
- **Consequence:** treat P1+P2 as one comparison with roughly 4-6 effective pieces of evidence, and two identifiable model misses (issue 3). Agreement between P1 and P2 is not replication.

**5. MAJOR: H1 "MIXED" is right by count but hides a refutation by size.**
- **Rule mismatch:** the protocol says ">= 6 of the 9". The scorer rescales to k·9/n, giving 4·9/7 = 5.14. The verdict is MIXED either way: 4/7, 4/9 literal, and 4/9 under any floor.
- **The H1-direction cells** (4C x3, 6C 3wk) have errors of 0.045-0.16. Three of the four are ≤ 0.08, about 1-2 SE, and the 4 C 3-wk one carries the week-3 dip.
- **Every cell with error beyond noise goes the other way.** In each, the model over-predicts loss:
  - 6C 4wk (0.18) and 6C 5wk (0.18);
  - 10C 3wk (1.23);
  - 10C 4wk (model says ripe, observed 3.2 d).
- Fix: "H1 MIXED by count; the clear misses contradict its direction (in 1990 the model over- rather than under-predicts storage loss at 6-10 C)".

**6. MAJOR: the 90% coverages (8/9, 6/8) tell us nothing.**
- **Widths:** P1 interval log-widths are 0.61-3.34 (median 1.96, roughly a 7-fold range). P2 widths are 0.20-3.11.
- **Same-width BLIND benchmark:** an interval of the same width centred on ratio = 1 covers 8/9 (P1) and 7/8 (P2), equal to or better than the model.
- **Intervals use only the "defined" draws.** At 10 C x 3-5 wk, 42-85% of draws are ripe-at-transfer or failed, and they are discarded. As a result:
  - 10 C x 4 wk is "covered" by the minority of draws that are not yet ripe, although the central prediction says ripe.
  - 10 C x 5 wk is "not covered", although 73% (c0.0) and 85% (c0.1) of the numerator draws predict ripe-at-removal, which is what was observed. At 10 C, coverage is inverted.
- **Draws for 6 C x 5 wk:** 33-46% say ripe at removal; observed 6.0 d.
- Fix:
  - Report P(ripe at removal) from the draws for each cell.
  - Report P(ripe) together with a width or interval score.
  - Make no calibration statement.

**7. MINOR: the central prediction depends on the chamber, and EMP is a weak opponent.**
- The scorer uses the c0.0 central. With c0.1, SL(6,5wk) = 1.06 d and SL(10,3wk) = 0.02 d:
  - matched P1: 0.395 vs BLIND 0.098;
  - matched P2: 0.475 vs EMP 0.282. EMP beats the model.
- "Beats the 1992 rule everywhere" is true only at family level and under c0.0. Cell by cell, EMP wins:
  - 10C/6C 2wk;
  - 4C/6C 5wk (0.08 vs 0.28);
  - 10C/6C 4wk (0.06, where the model says ripe).
- EMP is linear and predicts 0.5 d after 5 wk at 6 C (P1 MAE about 1.5), so beating it says little.

**8. MAJOR: BLIND is a fair null but not a rival model, and the MAE pools two regimes.**
- **0-6 C:** the true effect is about zero (2-6 C ratios 0.85-1.03), so BLIND is close to optimal by construction.
- **10 C:** BLIND cannot predict anything; its errors are 0.33-0.75 for 10C/6C at 2-4 wk and 4.1 at 5 wk.
- A pooled MAE therefore depends on the cell mix and on the 0.1 d cell.
- **Report the two regimes separately:**
  - (a) **0-6 C, "little change":** the model is right at 4 C. At 6 C it wrongly predicts a decline (0.76 by 5 wk; 4C/6C up to 1.43).
  - (b) **10 C timing:** the 2-wk value is right (4.7 vs 4.6 d; 10C/6C 0.67 vs 0.70). The model reaches ripe-at-removal between 3 and 4 wk (4.7 → 1.22 → 0.02). The fruit got there between 4 and 5 wk (4.6 → 4.1 → 3.2 → 0.1), so the model is about 1 week (0.5-2) early.

**9. MINOR: README wording.**
- "0-6 C ratios 0.85-1.03" should be 2-6 C, because 0 C x 5 wk is 1.32.
- "Beats EMP everywhere" should be "on family MAE, chamber 0.0" (issue 7).

**10. MAJOR: the "relation to holdout 3" paragraph is only partly supported.**
- (a) **Holdout 3 already pointed both ways.** It found too little ripening during a 6 C hold (a post-hoc rate-summation reading), and too much loss in a 15 C hold (model 65-79% vs observed 9-31%). So holdout 4's 10 C "too fast" repeats holdout 3's warm-storage direction rather than reversing it.
- (b) **"Too much loss at 6 C" in holdout 4 is weak.** The P1 6 C errors are 0.08-0.18, about 1-4 SE, and the 3-wk cell goes the other way. The robust 6 C evidence is the 4C/6C drift.
- (c) **"Slow start" cannot be checked in 1990.** There is no harvest-day control. The "slow start, then too fast" story joins two seasons, 1992 (early phase) and 1990 (late phase), so it is confounded with season, which holdout 3's audit called the largest uncontrolled factor.
- (d) **Other explanations fit equally well:**
  - a wrong temperature shape between 6 and 10-15 C (too slow at 6, too fast at ≥ 10);
  - onset or threshold behaviour;
  - a season effect.
- "One rate parameter would not obviously fix both" is plausible for one Arrhenius slope pinned at 20 C, since raising rate(6) also raises rate(10). But it is untested.
- Fix: restate as a hypothesis, and describe the 1990 pattern directly: at 2-6 C, shelf life plateaus at about 6-7.5 d from 2 to 5 wk; at 10 C it holds for 2-4 wk, then collapses.

**11. MINOR: there is no uncertainty statement at all.**
- Skipping p-values is right, but a labelled post-hoc resampling (issue 3) belongs in the README.
- Otherwise readers will take the 0.02-0.03 MAE differences, such as P2 under floors or 4-6 C P1, as meaningful.

## Defensible headline

In a blind test on one season's data (Hopkirk 1990, 20 cell means, no printed SE), the frozen model did **not** beat "storage does not change shelf life" on any matched comparison:
- log-ratio MAE 0.28 vs 0.10 for storage duration;
- 0.35 vs 0.15 for storage temperature.

The pre-registered "ADEQUATE" verdicts come only from scoring the baselines on two extra cells the model was excused from. Applying the protocol's own ≤ 0.1 d rule to the observations reverses both.

What the model got right:
- that 4 C storage barely changes later shelf life;
- the 10 C shelf life after 2 weeks.

What it got wrong:
- it predicted a shelf-life decline at 6 C that did not occur;
- it put the 10 C "ripe on removal" point about one week too early.

The 90% intervals are too wide to be informative. The cells share denominators and misses, so this is one comparison with about 4-6 effective data points, not two independent confirmations. It beats the 1992 empirical rule, which is a weak benchmark. Whether the storage-phase error is a time-shape problem, a temperature-shape problem, or a season effect cannot be separated with these data.
