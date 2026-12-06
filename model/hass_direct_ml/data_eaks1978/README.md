# Eaks 1978 Hass ethylene, digitised (P1 amendment 1)

AI-digitised (Claude), 6 Dec 2026, after `protocol_2d_trust_P1_amendment_1.json` was hashed and pushed (3f4d7d3).
Source: Eaks, I. L. (1978) J. Amer. Soc. Hort. Sci. 103:576-578, Figs. 1-2, right-hand axis (uL C2H4/kg/h),
dashed curves only. Page images: `model/Hass Avocado ML/research_phase_3_2026_11_11/data/sources/` (the PDF
itself is not committed). Fruit held from harvest at constant 20, 25, 30, 35, 40 C in flow-through chambers.

- `digitised_A.csv`: Claude. Axis calibration from tick pixels:
  - Fig. 1: day = (x - 641.8) / 74.7; value = (816.0 - y) / 0.6093.
  - Fig. 2: day piecewise-linear through tick x = 575, 650, 725, 803.5, 884, 960, 1039; value = (662.7 - y) / 0.611.

  Markers were read on 3-8x zoomed crops with a data-unit grid overlay.
- `digitised_B.csv`: an independent agent that did not see A (pixel-calibrated; method in its file and the
  commit message).
- `eaks1978_final.csv`: the mean of A and B (protocol rule), with |A - B| per point.

Limits:
- Near-zero values are limited by scan resolution, about +/-2-3 uL/kg/h. That is large on the log scale.
- The text states that 40 C ethylene stayed below 0.1 uL/kg/h. The plotted markers sit a few units higher, so a
  sensitivity run uses 0.1 for 40 C.
- The gas-volume convention and the fruit count per point are not stated in the paper.
- These figures were viewed in an earlier phase (research_phase_3); no model in this folder has used them.
