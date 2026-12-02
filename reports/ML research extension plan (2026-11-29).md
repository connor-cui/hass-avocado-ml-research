> **Superseded (2 Dec 2026):** see [SUMMARY.md](SUMMARY.md). The plan is kept for the record.

# Where ML can make this research-grade: review and plan (29 Nov 2026)

This review read the core papers in full:
- Gwanpua 2018
- Wendering & Nikoloski 2026
- Pleiss 2024
- Li & Wang 2025
- the augmentation guide
- the two data-compilation PDFs

It also covered the 536-row master and every Hass and tomato data file, all earlier Hass ML studies (Steps 1–5, `direct_ml`, Phases 2–5, the 380k-fit benchmark, the cold-storage hybrid) and the 2020–2026 literature. Nothing in the protected notebooks or the master data was changed.

## 1. What the earlier work already settled (don't repeat it)

- **The published mechanism wins at constant temperature.** Across Steps 2–4, `direct_ml`, Phases 3–5 and about 380,000 benchmark fits, no direct ML model or residual hybrid beat it on held-out Hass barrels.
- **ML only helped after cold storage.** There, boosted trees using mechanism outputs gained modestly over the mechanism, but the external confirmation was mixed: 4 of 6 Meir arms, 7 of 16 units overall.
- **Gaussian-noise copies carry no information**, so they can't help. Shape/amplitude models and more ML families add nothing.
- **Why deep learning has failed so far:** every ethylene dataset here has 4–10 independent groups. Deep learning cannot be justified on that.

## 2. Weaknesses found that a study can actually improve

| # | Weakness | Evidence | What it means |
|---|---|---|---|
| W1 | **Gwanpua's validation is not independent.** The validation barrels come from the same harvest batch, initial firmness and hue were refitted, and the same three temperatures were reused. | Gwanpua p13, p18 | The model has never been tested on another harvest. That was the project's "blocked" item. |
| W2 | **The temperature rule is the weakest transferred assumption.** The activation energies come from one harvest at 5/10/20 °C. EaEHue = 275 kJ/mol is extreme: from 20 to 25 °C it multiplies the hue rate by 6.6, and from 10 to 25 °C by 380. | Table 2; checked by calculation | The tomato work runs at 20–25 °C and pools series across temperatures, so its temperature effect comes entirely from avocado values. |
| W3 | **Identifiability.** About 20 kinetic parameters plus 18 initial values are fitted from 9 barrels. Several SDs are 50–100% of the mean. No profile likelihood or Bayesian analysis has been done. | Table 2; W&N p21 | Point estimates hide which parameters the data actually pin down. The tomato MCMC found one ridge shared by every cultivar (log Vmax with log kdiff, kclim against fclim₀). |
| W4 | **Firmness and colour have never been modelled by any ML study here.** All Hass ML used ethylene only. | Every report | These quality outputs matter most to growers, and they are the cheapest to observe (photographs). |
| W5 | **Inconsistencies in the paper.** The text says Km,soft ≈ 15 × Km,hue but Table 2 gives ≈ 4×. Eq 13 says ±10% but the Fig 9 caption says the estimate limits were used. "EaC2H2" is a misprint. | Gwanpua p18–20 | Worth stating in a write-up; they don't change the code. |
| W6 | **Data-quality items** (not edited; for your decision). Cherry emission is [0,1,11,28,8] in the audited master vs [0,1,11,29,10] in the notebook. Cherry hue has two measurements of probably the same figure, so they shouldn't be pooled. Gwanpua Fig 3 has an implausible 54.6 → 5.0 → 47.8 dip and possibly double-read markers. The Fig 8A gas file is a copy of the trace (mislabelled "F8B") rather than an independent read. Day-0 points are shared across arms, which leaks if those arms are split across folds. | Data inventory | These change error bars and fold design. |

## 3. The opening: a large, independent Hass dataset

Xavier, Rodrigues & Silva (2024, *Foods* 13:1150; data doi 10.17632/3xd9n945v8.1):
- **Fruit:** 478 Hass avocados from one Portuguese harvest (2022).
- **Images:** each fruit photographed daily from two sides in a fixed lightbox with a DSLR at fixed settings, 14,722 images in total.
- **Temperatures:** 10 °C, 20 °C, and room temperature (15.8–21.7 °C).
- **Labels:** a 5-stage ripening index per photo from two trained raters, with per-fruit IDs.
- **No ethylene or firmness measurements.**
- **Published uses so far:** two pure CNN classifiers. No mechanistic model has been linked to it.

This turns n = 5 barrels into **n = 478 fruit**. It is the first setting in this project where deep learning and hierarchical statistics have enough independent units. It is also a harvest independent of Gwanpua's, which directly addresses W1 and W2.

**Already frozen** in `model/hass_independent_harvest/frozen_predictions.json`, SHA-256 `e201e0f8…`, before any download:
- **Colour (H1):** the published model predicts a colour-change half-time ratio of 3.35 for 10 °C vs 20 °C (90% Monte Carlo interval 2.71–6.65 over the Table 2 uncertainty).
- **Firmness to 15 N (H2):** 2.63 (2.13–4.60).
- **Ordering (H3):** room temperature at an 18.7 °C mean should ripen about 8–12% slower than 20 °C.

The dataset paper's own summary already hints the opposite: slopes give a ratio of about 2.07, and the room-temperature fruit ripened faster than the 20 °C fruit. That was seen before freezing, so it is recorded but not counted as a result.

## 4. Proposed research study (ranked components)

**Title (working):** *Testing a transferred mechanistic ripening model on an independent harvest of 478 Hass avocados using deep-learning colour phenotyping and hierarchical Bayesian calibration.*

1. **Deep-learning phenotyping (computer vision).** Segment each fruit with the project's cached U²-Net-P detector, validated on a hand-labelled subset, then compute per-fruit-per-day CIELAB colour. The result is about 7,000 fruit-days of colour time series. Report segmentation IoU and the agreement between the two sides of each fruit.
2. **Blind independent-harvest test (H1–H3)** of the frozen published predictions. This is the first validation of Gwanpua outside its own batch.
3. **Hierarchical Bayesian calibration.** Use the tomato study's emulator and MCMC code with fruit-level random effects on fclim₀ and initial hue, exactly the stochastic variables Gwanpua p21 proposes. Ethylene is a latent state; the ripening index enters as an ordinal observation. Estimate the colour activation energy from the 10 vs 20 °C contrast and compare it with 275 kJ/mol. Validation is grouped by fruit, with the room-temperature group as an out-of-condition test.
4. **Early-warning shelf-life forecasting** (ML benchmark, grouped by fruit). Predict days-to-ripe from the first *d* days of photos with three approaches:
   - pure deep learning (a CNN like Xavier's, or CNN features plus a sequence model);
   - mechanistic per-fruit Bayesian forecasting;
   - a hybrid that feeds mechanism posteriors to the learner.

   Mudau et al. (2026) show that random image splits inflate accuracy, so every split here is by fruit.
5. **Transfer to tomato.** Use the avocado posterior on the shared, dimensionless structure as a weak prior for the cherry-tomato fit, then measure the negative-transfer gap. The tomato study already measures this for within-tomato pooling.

**Supporting work that needs no new data:**
- (a) Finish the tomato study, which is running now. It tests single cultivar vs all wild-type.
- (b) Global sensitivity analysis (Sobol on the emulator) plus a profile-likelihood identifiability audit.
- (c) Bayesian optimal design of the next cherry-tomato experiment: which temperatures and sampling days most reduce posterior uncertainty, including whether to use one cultivar or several.

**Novelty, as far as can be told:**
- No UDE, Bayesian or SBI calibration of an ethylene-autocatalysis ripening ODE has been published.
- No one has coupled the Hass photo time series to a mechanistic colour model.
- Do not claim "first scientific ML for postharvest": Guo, van der Sman et al. (2026, PHB&T 234:114103) exists and must be cited.

## 5. What is needed from you

- **Permission and a manual download** of the Mendeley dataset: Mendeley blocks automated download. Its size isn't stated anywhere I could read; 14,722 DSLR photos is likely many GB. Check the license on the page; the paper is CC BY 4.0.
- **A decision on the cherry values:** keep the legacy [0,1,11,29,10] or move to the audited [0,1,11,28,8].
- If this is going to a competition or a class, the write-up should be in your words. The code, frozen predictions and results files here are the evidence record.
