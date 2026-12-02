# Dataset usability rubric (shared by all auditors)

Purpose: decide whether a published tomato dataset can be used to calibrate, validate
or test the five-state Gwanpua (2018) ethylene model transferred to tomato
(`model/ethylene_model_core.py`). The model integrates ODEs over **time in days** at a
**fixed storage temperature** (rates scaled by Arrhenius terms) and is fitted jointly to
**ethylene production (uL/kg/h)** and **hue**. The user's own real series is
days [0,3,5,7,9], ethylene [0,1,11,29,10] uL/kg/h, HSV hue [65.38 ... 14.12] deg, 25 C.

Score each criterion 0 / 1 / 2 and add them (max 20). Record the evidence (quote the
Methods sentence or figure axis) for every score. Mark "unverified" when the full
text could not be read; never guess.

| # | Criterion | 2 = good | 1 = usable with work | 0 = fails |
|---|---|---|---|---|
| C1 | Genotype / treatment | Untreated WT of the named cultivar | WT mock/buffer/empty-vector control, or WT in mild treatment | Mutant/transgenic only, or cultivar unconfirmed |
| C2 | Time axis | Detached fruit, explicit days after harvest | Days after breaker or DPA with dates that map to days | Stage labels only (MG/Br/RR) with no day mapping |
| C3 | Number of time points | >= 6 | 4-5 | <= 3 |
| C4 | Climacteric coverage | Pre-rise, peak and decline all present | Two of three | One phase only |
| C5 | Temperature | Constant and stated (storage = assay) | Stated but assay differs, or "room temp" with a number | Unstated, field/on-vine fluctuating |
| C6 | Colour on same experiment | Hue angle, or CIELAB a*,b* (hue computable) | a* only, a*/b* ratio, colour index, or calibrated photos | None or visual stage only |
| C7 | Ethylene units | Rate per mass per time, convertible to uL/kg/h | Convertible with an assumption (e.g. headspace ppm with stated mass/volume) | Concentration only / not convertible |
| C8 | Uncertainty | n and SE or SD stated | One of n or error type | Neither |
| C9 | Accessibility | Numbers in table / supplement / repository | Clear open-access figure (digitisable) | Paywalled or poor figure, not opened |
| C10 | Independence | Own fruit batch, not shared with any other listed dataset | Same lab as another dataset, different experiment | Same experiment/control as another dataset |

Verdict from total and hard gates:
- **Core** (>= 15 and C1 >= 1, C2 = 2, C3 >= 1): usable for calibration.
- **Support** (10-14, or a core candidate that fails one gate): validation/test or one module only (e.g. ethylene-only).
- **Reject** (< 10, or C1 = 0, or C7 = 0): list but do not use.

Also note: harvest maturity at start, whether 1-MCP/ethylene/propylene was applied to the
control, mass per fruit if given, and any duplicate with the user's integrated workbook
(`data/experimental/Ethylene_Integrated_536_With_Hue.xlsx`).
Colour note: CIELAB hue angle h = atan2(b*, a*) is NOT the same scale as the model's
OpenCV/HSV hue; record which colour space was used.
