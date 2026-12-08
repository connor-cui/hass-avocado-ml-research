# Figure captions (CFP-paper format)

Redrawn from saved results by `make_figures_cfp.py`; numbering follows the original `figures/` folder.
Figure 1 (`fig1_chile_forecasts.png`) is not redrawn: its forecast curves were never saved and could only be
recreated by refitting the models.

**Figure 2.** Forecast Error on the Training Harvest (Spain) and the External Harvest (Chile), v1 Run.

*Note.* Mean absolute error (MAE, Hz) of per-fruit resonant-frequency forecasts, averaged over fruit. Panel (a) uses
one known reading per fruit (k = 1, day 0) and panel (b) two known readings (k = 2). Hatched bars are the Spain
cross-validation folds (18 °C); solid black bars are the external Chile test (12 °C, 59 fruit). Bars are clipped at
600 Hz and the clipped values are printed above them. The dotted line is the v1 "noise floor ≈ 96 Hz"; the README
errata (1 Dec 2026) withdraw that figure. These are the preregistered v1 scores (`results/spain_scores.csv`,
`results/chile_scores.csv`): the errata also note that v1 Spain folds were grouped by label rather than by fruit (about
3× too many units) and that the Chile k = 2 comparison is confounded for the ML models, so k = 1 is the clean
comparison. Corrected exploratory (v2) scores are in `results_v2/`. Data: Landahl and Terry, Cranfield University,
doi 10.17862/cranfield.rd.11764188 (CC BY 4.0).

**Figure 3.** Calibration of Resonant Frequency Against Destructive Firmness, Spain Harvest.

*Note.* Open circles are the 103 usable destructive Spain fruit (frequency is the mean of the two lasers; impacts
outside 250–2,500 Hz are treated as failed). The solid line is the least-squares fit log10(max load, lbf) =
-1.134 + 0.00155 × frequency (r = 0.92, residual SD = 0.231), from
`results/calibration.json`. The calibration sets the ready-to-eat bound of 7 lbf at about 1,281 Hz.
Data: Landahl and Terry, Cranfield University (CC BY 4.0).
