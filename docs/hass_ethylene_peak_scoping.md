# Branch `hass-ethylene-peak`: scoping note (nothing run yet)

AI-written (Claude), 11 Dec 2026. The branch starts from `main` at the end of the current Hass work. It is for
discussion with the student before any method is ported. No model, fit or score exists on this branch yet.

## The question

Predict **when Hass fruit reach the climacteric ethylene peak** under a given storage and ripening history.
Possibly also predict how high the peak is. This would replace or sit beside the current target, "days to eating-ripe / shelf life".
It is meant to be one part of the research paper.

## Why it may suit the project better

- The Gwanpua et al. (2018) ODE simulates ethylene production directly, so peak timing is a model
  output. The current target needs an extra step: a ripeness endpoint that papers define in many
  different ways (hand squeeze, firmometer, penetrometer, colour, or undefined).
- Ethylene peak timing is a physiological event, and the literature measures it with gas chromatography (GC).
  It should be less dependent on each lab's definitions than "eating-ripe", though sampling interval still limits it (daily or worse).

## What data exist (counted, not yet checked)

- **Open database** (`data/hass_ripening_db/merged/ripening_times_analysis.csv`): 96 independent rows have a
  climacteric/respiration/ethylene-peak endpoint, from 5 sources (63 rows unseen, 33 seen).
  - This endpoint column mixes **respiration (CO2) peaks** with **ethylene peaks**. They usually come close
    together but are not the same, so they must be split first.
- **Ethylene time series already used** (seen): Eaks 1976/1978/1980/1983, Zamorano 1994, Meyer 2010,
  Arpaia 2018 and others. These were the calibration and test data for Studies 1–3 and P1b.
- **Not yet extracted:** the database was built for days-to-ripe and firmness, so many sources plot
  ethylene curves that nobody digitised. A wave 3 extraction of ethylene-peak day (and height) is
  probably needed. It would reuse the same double-read and third-read protocol.
- **Sealed groups:** three groups stay sealed. Whether they contain ethylene curves can only be checked
  after a model is frozen against them.

## Methods that could carry over (to decide together)

1. **Frozen temperature factor vs temperature-blind ML** (the current headline), with peak day as the target.
2. Blind holdouts 1–4 rescored on peak timing, where those papers report it. That would be post hoc, so it has to be labelled.
3. Study 2c / 3 machinery (simulation-based inference, emulator + hierarchical Bayes). These already work on ethylene curves.
4. Database meta-analysis: peak day vs storage temperature, storage time and ripening temperature, across sources.

## Rigor rules (unchanged)

Preregister and hash before scoring. Keep folds honest. Two independent AI audits. Log deviations, never backdate
them. Label AI-written code. Report failures. The student writes conclusions and the AI disclosure.

## Open questions for the talk

- Peak counted from harvest, or from removal from storage?
- Ethylene peak only, or accept respiration peak as a substitute (labelled)?
- Replace the current target, or add peak timing as a second endpoint?
- Should the Ailsa Craig tomato case (whose measured emission peaks at day 7) be aligned with this? That stays on the
  tomato branch and is not touched here.
