# How strongly does temperature control Hass ripening timing? A cross-harvest synthesis (exploratory)

> **Errata (2 Dec 2026, after independent review).**
>
> 1. **The comparison with "climacteric 59" is circular and compares different kinds of quantity.** The Gwanpua air barrels are the calibration data behind Eaclim = 59, and the day of the ethylene peak gives a composite, apparent activation energy, not Eaclim. Gwanpua's own model implies apparent *timing* activation energies of about 67 (firmness) and about 86 (hue) kJ/mol, not 275, so "far below hue 275" is a category error.
> 2. **The Gwanpua estimate is fragile.**
>    - The 5 °C barrel barely reaches a climacteric (peak 1.6 against 46.8 µL/kg/h at 20 °C).
>    - Readings are 2–4 days apart.
>    - The pairwise values are 97 kJ/mol (5–10 °C) and 35 kJ/mol (10–20 °C).
> 3. **There are effectively only two harvests.** Using one estimate per harvest, μ = 58.5 [28, 93] kJ/mol, and the 10 °C / 20 °C ratio predicted for a new harvest is 1.0–5.6×. The between-study spread τ mostly reflected the gap between the T3 and T5 endpoints. The "leave-one-study-out" check was really leave-one-estimate-out.
>
> **What survives:** Xavier's two endpoints give apparent timing activation energies of 58–63 kJ/mol, similar to the firmness-timing value Gwanpua's model implies (about 67). Nothing is pooled confidently.

**Extends.** Gwanpua et al. 2018 fitted activation energies to one 2017 New Zealand harvest: climacteric 59, softening 136 and hue 275 kJ/mol. This analysis asks whether the temperature sensitivity of *ripening timing* holds across independent harvests.

**Registry.** [hass_registry.csv](hass_registry.csv), built by [registry.py](registry.py), has 28 Hass study × condition × endpoint rows:
- Gwanpua 2018 ethylene-peak days (from the integrated master);
- Eaks 1983 cold-storage series (20 °C only, so not used for temperature);
- Xavier 2024 median stage-3 and stage-5 days;
- Cranfield firmness half-times.

Only untreated (air) Gwanpua barrels are used: dosed barrels peak when the ethylene is applied.

## Per-study estimates

Each is the slope of log(time) against 1/T.

| Study (harvest) | Endpoint | Temperatures (°C) | Ea, kJ/mol |
|---|---|---|---:|
| Gwanpua 2018 (NZ 2017) | ethylene peak, air barrels | 5 / 10 / 20 | 54 ± 29 |
| Xavier 2024 (Portugal 2022) | stage 3 median day | 10 / 20 | 63 ± 0.6* |
| Xavier 2024 (Portugal 2022) | stage 5 median day | 10 / 20 | 58 ± 1.9* |
| Cranfield (Chile vs Spain) | firmness half-time | 12 / 18 | 29 (origin confounded; not pooled) |

\* Fruit bootstrap of medians of whole days. These standard errors are understated.

## Random-effects result

The model uses grid Bayes with priors μ ~ N(70, 50) and τ ~ HalfNormal(50) ([meta_results.json](meta_results.json)).

- **Pooled Ea:** 61 kJ/mol [44, 77].
- **Between-harvest SD:** 8.5 kJ/mol [1, 43].
- **Predicted 10 °C ÷ 20 °C slowdown for a new harvest:** 1.5–3.8×.
- **Leave-one-study-out:** each left-out estimate falls inside its prediction interval, but the intervals are wide.

## Reading

Across two harvests on different continents, Hass ripening timing has an apparent activation energy of about 55–63 kJ/mol. That **matches Gwanpua's climacteric parameter (59)** and is far below the hue parameter (275). This is consistent with the thermal-time study, where the hue-based transfer failed.

**Limits**
- Only k = 3 estimates, and two of them come from the same Xavier fruit.
- One condition per temperature in Gwanpua (single barrels).
- Endpoints differ between studies.
- All data were previously seen.

**What would make it confirmatory:** a frozen prediction tested on a third harvest measured at two or more constant temperatures.
