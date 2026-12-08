# Plain-black figures in the CFP paper format (8 Dec 2026)

All Hass data figures are redrawn in plain black in the format of the student's CFP paper: Arial, left and bottom
axes only, no gridlines, no in-plot titles, frameless legends, and series told apart by line style, marker and
hatching. Each figure has a bold "**Figure N.**" caption with a *Note.* in its folder's `captions.md`.

They are redrawn from saved results only, and are ADD-ONLY: the original figures are kept unchanged. Shared style:
`model/plot_style.py`. PNGs are in git; matching PDFs sit beside them locally, because the repository ignores PDFs.

| Folder | Figures | Originals |
|---|---|---|
| `model/hass_blind_holdout/figures/` | 1-3 | new (blind holdout, hardest baseline) |
| `model/hass_cranfield_firmness/figures_cfp/` | 2-3 | `figures/fig2`, `fig3` |
| `model/Hass Avocado ML/chamber_ethylene/figures_cfp/` | 1 | `chamber_histories.png` |
| `model/Hass Avocado ML/step_3/figures_cfp/` | 1-2 | `figures/v2/comparison/*` |
| `model/Hass Avocado ML/step_4/figures_cfp/` | 1-3 | `verified/*.png` |
| `model/Hass Avocado ML/research_phase_3_2026_11_11/figures_cfp/` | 1-5 | `figures/final/*` |
| `model/Hass Avocado ML/direct_ml/multi_approach_augmentation/figures_cfp/` | 1-9 | `figures/verified_final`, `refinements`, `stability`, `eaks_separate` |

**Not redrawn:**
- `hass_cranfield_firmness/figures/fig1_chile_forecasts.png`: its forecast curves were never saved, and redrawing it
  would need the model fits re-run.
- `multi_approach_augmentation/figures/verified/`: byte-identical to `verified_final`.
- Paper scans, digitisation overlays and photo QC crops, which are not data plots.
