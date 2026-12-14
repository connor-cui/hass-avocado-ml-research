# Micro-Tom facts sheet for the Model-IT 2027 abstract (development data only)

AI-written (Claude), 2026-12-13. **This is not abstract text.** The abstract is the student's to write. This sheet
lists what is true now, with its label, its number, the file it comes from, and the wording to avoid. It is
updated whenever a result changes. Strategy and ranked paths: `reports/Model IT abstract deficits and paths.md`.

Labels:
- **declared**: the protocol fixed it before any fit;
- **post hoc**: chosen after seeing results;
- **exploratory**: a diagnostic, never a verdict.

## 1. What exists

| Fact | Label | Number | Source |
|---|---|---|---|
| Gwanpua et al. (2018) five-state avocado ethylene model, transferred to Micro-Tom with structure kept | declared | 5 states, Arrhenius temperature | `docs/`, protocol v1.0 |
| Data digitised from published figures by two independent AI passes (not human) | declared | 10 development series (9 fitted, 7 scored); 8 test series hash-locked | `docs/micro-tom_model_it_end_goal.md` |
| Leave-one-laboratory-out cold-start forecasting against SITAR, a flat curve and a peak-aligned mean curve | declared | 3 held-out labs | `results/phase7_dev_results.md` |
| External test: hash-locked, scored no earlier than 1 June 2027 | declared | up to 4 labs (Phase 4 checks pending) | protocol v1.0 s.11 item 8 |

## 2. Main development result (the honest headline you cannot avoid)

| Fact | Label | Number | Source |
|---|---|---|---|
| The model loses to SITAR at cold start | declared | 1 tie, 2 losses; mean score 0.947 vs SITAR 0.759, flat 0.883 | `phase7_dev_results.md` primary table |
| The declared variant with the tighter lab-scale prior (V4) wins one lab but fails the rule | declared | P05 d = -0.483 vs the package; 1 of 3 folds improved | same, V4 |
| Verdict sets agree so far (grid); the rest are still running | declared | sens_grid agrees | same, verdict sets |

## 3. Why it loses (the diagnosis, which is the novel part)

| Fact | Label | Number | Source |
|---|---|---|---|
| Both forecasts miss the ripening onset by days, and the model's timing error is no larger than SITAR's | exploratory | peak-day RMS error 5.6 d (model) vs 6.2 d (SITAR) | `phase7_dev_results.md`, oracle section |
| The same timing error costs the mechanistic curve more | exploratory | cold scores 0.937 vs 0.742 (lab mean, middle grid T) | same |
| Setting only the initial climacteric state from the observed peak day (every fitted rate unchanged) cuts the model's error by 45 % | exploratory, oracle | 0.937 to 0.518 | same |
| With each method's onset set from the peak day, model and SITAR are level | exploratory, oracle | 0.466 vs 0.445 (P04 + P05); 0.513 vs 0.491 pooled | same |
| Temperature does not absorb the timing error (Arrhenius path, 10-35 C) | exploratory | 0.933 vs 0.937 | same |
| The oracle-f0 result repeats in all three fitted packages (primary, V4, V1); the "shift, not a rate change" result repeats in primary and V1 but not in V4's P05 fold (Km_clim does as well there) | exploratory | oracle f0 0.52-0.54 lab mean; on P04 + P05, 0.46-0.48 vs SITAR 0.445 | same, robustness section (corrected after critique H) |
| The held-out curves need a time **shift**, not a rescaling: setting the initial state from the peak day keeps the fitted width (P04 half-height width 6.5-8.9 d vs cold 8.9 d) and scores 0.55; matching the same peak day with kclim or a uniform stretch narrows the peak (0.9-6.5 d) and scores 1.68 / 1.17. Compatible with an onset (harvest-maturity) error or any other pure time shift | exploratory, oracle | P04 lab means | same, rate oracles (corrected after critique G); does not repeat in V4's P05 fold (critique H) |
| In the transferred model one state sets both the starting ethylene level and the onset (quasi-steady-state start), so 1-3 early readings fix the level but push the onset later (P04, P09); the model improves only in P05. SITAR improves by 3 readings in P04 | exploratory | model 0.97 to 1.17 without P09; SITAR 0.79 to 0.71 | same, informed early points (corrected after critique G) ; freeing the level (prior SD 3) cuts the damage (k = 3: 0.93 to 0.78) but the model still does not beat its cold start |
| Onset uncertainty explains much of the interval under-coverage | exploratory | model 90 % coverage 0.61 to 0.83 with onset spread | same, onset-spread section |
| Onset information is worth having even when imperfect | exploratory, oracle | onset error SD 2 d: model error 0.59, flat curve 0.87 (lab mean) | same, onset precision |
| The onset state needed varies widely within "mature green" | exploratory | logit gap 0.08 to 1.18 | same |

## 4. Novelty statements and what blocks them

| Statement ("to our knowledge") | Status | Source |
|---|---|---|
| First leave-one-laboratory-out test of a mechanistic fruit-ethylene model | supported (179 citing papers scanned; Google Scholar not reachable) | `research_notes/.../forward_citation_check.md` |
| First comparison of a mechanistic fruit-ripening model with a shape-invariant (SITAR) growth-curve model | supported | same |
| First transfer of the Gwanpua (2018) model to another species | **blocked** until Ediati et al. 2024 (10.1007/s11947-024-03693-6) is read through a library | same, follow-up |
| Splitting forecast error into timing and form | **not new**: cite Mass 2002, Gilleland 2009, Ehret & Zehe 2011 | `novelty_gaps_and_referee_risks.md` |

## 5. Strongest honest framings (ranked; the student picks and writes)

1. **Two-cultivar transfer scorecard inside abstract A.** The same transferred model won its locked test on Ailsa
   Craig and lost in development on Micro-Tom. In Micro-Tom the loss traces to ripening onset: given the onset, it
   is level with a data-driven comparator. Micro-Tom's locked test is scheduled for 1 June 2027.
2. **Stand-alone "anatomy of a failed transfer" poster.** Needs the novelty statements in section 4 and carries the
   salami-slicing risk described in the report.
3. **No Micro-Tom text now.**

The message survives any June outcome: "a transferred mechanistic model's cross-lab deficit was ripening onset,
which needs a harvest-maturity measure the source studies do not report".

## 6. Wording to avoid

- "validated", "outperforms / beats SITAR", "matches SITAR", "significant";
- "kinetics are correct / sound", "the error sits in the onset state" (say "compatible with");
- "first transfer" (until Ediati is checked), "first" without "to our knowledge";
- "digital twin", "generalisable", "upper bound" without "uses the scored series";
- "2 of 3 labs" for the oracle, "practical target of 2-3 days", "forecast" for oracle numbers;
- "blind digitisation" (say "two independent AI digitisation passes");
- "confidence interval" for designed envelopes;
- "pre-registered" (say "hash-locked" or "declared before any fit").

## 7. Open items before 15 Dec

- The rest of the verdict sets (queue running), then the final development verdict.
- Ediati et al. 2024 methods (library access).
- Optional human WebPlotDigitizer check of 2-3 development series (answers the "two AI passes" objection).
- The test-set lab count under the stricter rules ("up to four laboratories" until confirmed).
