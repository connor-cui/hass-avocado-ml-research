# What changed in this simplified copy

This folder is a copy of `WT_synthetic_data`. The original folder was not modified. All outputs are written here, not to the original folder. On 22 November this folder was renamed from `WT_synthetic_data_simplified` to `WT_synthetic_data_Claude` and reorganized into `code/`, `outputs/`, `text/`, `agents/` and `archive/` (see the folder's README.md); rerunning every notebook afterwards gave byte-identical results.

**Round 1 (code):** only code cells were changed, as described below.

**Round 2 (text, at the owner's request):** the markdown text boxes and figure captions in all three notebooks were rewritten to explain the generation process step by step, explain the source papers with page and equation numbers, and give a reason for every number. The text was drafted with the `technical-writing` and `writer` skills, checked against a deep-research report (`agents/deep_research/Synthetic data method explanations.md`, notes in `agents/deep_research/research_notes/`), then put through two rounds of independent critique, with every point fixed after each round. The owner's own text in the mechanistic notebook (its first cell) was kept, with only short definitions added in parentheses. The text was then condensed to about the original length (noise 1,246 words, Gaussian process 1,017, mechanistic 1,763), keeping the theory and the papers and dropping code-level detail. Every code cell gained a short plain-language header comment; a parse check confirmed the comments change no code. Code cells and their order did not otherwise change in this round, except one plot legend in the noise notebook ("2% comparison: 2%" now reads "Guide's example: 2%"), which changes no data.

## Gaussian_Noise_WT.ipynb
Paper: Mehreen augmentation guide, pp. 4–5 (`value * (1 + normal noise)`).
- The noise rule is now one plain line that matches the guide's example. Seeds, 5% setting and 2,000 replicates are unchanged.
- The data loading is split into numbered steps with plain `if`/`assert` checks and small helper functions (`find_project_root`, `file_fingerprint`, `read_json`).
- The settings checks are shorter and easier to read.
- Export: each file is written directly and read back to check it. The staging-folder machinery (`TemporaryDirectory`) was removed. That staging folder caused the original's output files to get owner-only Windows permissions, which is why some original CSVs can't be opened by other accounts.

## Gaussian_Process_WT.ipynb
Current version (19 November):
- One calculation path: the Cholesky solve from Rasmussen & Williams (Algorithm 2.1, p. 19). The earlier `MATCH_ORIGINAL_EXACTLY` switch and its alternative `np.linalg.solve` branch were removed. Results go to `outputs/gaussian_process`.
- Curve draws use NumPy's built-in `rng.multivariate_normal(..., method="eigh")` instead of a hand-built eigenvector factor, with the same random stream.
- The grid de-duplication uses one plain "distance to nearest measured day" rule; the score weights are a plain normalized `exp` instead of `scipy.special.softmax`.
- Removed code that never affected the curves: a numerical condition-number diagnostic, a save-and-read-back check, a few repeated assertions and descriptive-only `run_info.json` fields. Code fell from 265 to 231 lines, not counting comments.
- 20 November: removed the RBF comparison kernel. Only Matérn 5/2 generates curves; RBF appeared only as an extra column in the leave-one-out check. The kernel function now has one formula and no kernel argument. Code is now 222 lines. The curves, figure, Matérn and straight-line check errors and noise check are unchanged.
- Result: `trajectories.csv`, `posterior_mean.csv`, `source_observations.csv`, `series_review.csv`, the figure, and the accuracy-check and noise-check results are byte-identical to the original notebook. `run_info.json` is shorter, since the removed diagnostics are no longer recorded.

An intermediate version (12–16 November) used `np.linalg.solve` instead of Cholesky, which shifted drawn curves by up to 0.03 µL/kg/h through rounding; `agents/verification/verification.json` records that comparison. The folder `archive/gaussian_process_exact` is left over from that period and duplicates the current results.

## Mechanistic_Monte_Carlo_WT.ipynb
Paper: Wendering & Nikoloski (2026), Monte Carlo parameter sampling with manually defined acceptance checks. Gwanpua et al. (2018) equations are used unchanged through `model/ethylene_model_core.py`.
- The second sampling round uses `rng.multivariate_normal(mean, covariance, method="cholesky")` instead of building the Cholesky factor by hand. This gives **identical** draws.
- The project-folder search is a plain loop.
- Export: direct write and read-back check.
- The equations, parameter bounds, screening rules, solver settings and model-hash checks are unchanged.

### 20 November: extended to all four WT experiments
At the owner's request the mechanistic notebook now simulates Rojito, Micro-Tom and Ailsa Craig as well as the cherry control. This is a scientific extension, not a simplification.
- New `mechanistic_wt_model.py` runs the unchanged model equations (imported from `model/ethylene_model_core.py`, which was not edited) at any storage temperature and over any span of days. For the cherry control it gives bit-identical results to `model.simulate`.
- New `Mechanistic_Fits_WT.ipynb` fits $V_{max}$, $k_{diff}$, $k_{clim}$ and $f_{clim,0}$ to each new experiment's ethylene readings (same multi-start least squares as the cherry fit) and saves `outputs/mechanistic_fits/wt_fits.json`. The cherry control keeps its existing fit. Assumptions: Arrhenius temperature scaling (Eq. 11), starting emission equal to the first reading, hue-enzyme rate held at the cherry value.
- `Mechanistic_Monte_Carlo_WT.ipynb` loops over the four experiments with the same sampling. Seeds: cherry keeps 20261107, the others use 20261107 + dataset number. The shape screen now requires an interior peak and falling emission at the last day; the "rising at the start" test was dropped because the Micro-Tom model dips slightly before rising. For the cherry control this changed nothing.
- Result: 445 Rojito, 447 Micro-Tom, 337 Ailsa Craig and 379 cherry curves (294,418 rows). The cherry curves, counts and second-round covariance are identical to before; in `attempts.csv` and `source_observations.csv` the empty cherry `cultivar` column is now stored as text.
- Caveats: Micro-Tom's weekly readings don't pin its peak (best fit peaks at 22 µL/kg/h between readings; a fit peaking near 9.5 is almost as good). Ailsa Craig's curves are very sensitive to the rates: 77% of accepted curves peak above twice its highest reading.
- Text: only the passages that said only the cherry control is simulated, and the results and captions that described a single experiment, were changed.

## 23 November: five Üstün et al. (2022) cultivars added to all methods
At the owner's request, 55 readings from five big-fruited cultivars (Olmeca, Torry, Yükselköy, Gülpembe, Alberty; Üstün et al. 2022, *J Sci Food Agric* 103:176, doi:10.1002/jsfa.12129, Fig. 7) were added to the four verified WT experiments. This is a data extension, not a simplification.
- **Why they were excluded before.** The master table marks them "Not verified" with no storage temperature. The owner's audit (`inputs/ustun_2022_evidence/Ethylene_corrections_ledger.csv`, row 17) has since checked every point against the figure, with three corrections: Yükselköy day 0 1.25 → 1.7, day 9 1.35 → 1.17; Alberty day 1 0.60 → 0.73.
- **Temperature.** Not stated in any accessible source (paper closed-access; see `inputs/ustun_2022_evidence/Ustun 2022 ripening temperature.md`). Set to an **assumed 20 °C**, the temperature the Erkan lab uses in its other tomato studies. Every row in every output now has `temperature_status` ("reported" or "assumed"). The noise and GP methods don't use temperature; in the mechanistic fit a constant temperature is absorbed by the fitted rates, so the curves barely depend on it, but the fitted reference rates do. Leave the assumed rows out of any model that learns from temperature.
- **How.** New `code/ustun_supplement.py` reads the rows from the master table (unchanged), checks they still match `inputs/ustun_2022_readings.csv`, applies the corrections and the labels, and appends them. Each notebook calls it once after selecting the verified rows. The master table, the eligibility rules and the shared project modules were not edited.
- **Seeds.** Unchanged rule (base seed + dataset number), so every output for the original four is byte-identical apart from the new `temperature_status` column (and `sheet_ethylene_uL_kg_h`/`value_note` in the source-observation tables). Checked against a backup.
- **Quality test ("only include if it improves results").** Fits: RMSE 0.11–0.16 µL/kg/h, 3–8% of each highest reading (first four: 1–7%). GP: no negative-root artefacts; noise-allowance changes under 5% of each peak. Monte Carlo: Olmeca, Torry, Yükselköy and Alberty passed (330–455 curves, none above twice the highest reading). **Gülpembe failed** (86% of curves above twice its highest reading, median curve peaking near 14 against readings of 1–2.65), so it is left out of the Monte Carlo only (`ustun_supplement.MONTE_CARLO_EXCLUDED`); it stays in the noise, GP and fit outputs.
- **Results.** Noise: 9 tables (82 readings × 2,000). GP: 9 × 256 curves (236,032 rows). Mechanistic: 8 experiments (614,607 rows); fits for all 9 in `wt_fits.json`.
- **Caveat.** Yükselköy's highest reading is on day 1, so its fit finishes the whole rise in the first day and its rates are poorly pinned down. All five cultivars come from one paper: keep them together in any split.
- **Text.** Scope statements ("four experiments", "27 readings") were updated, and new figures and captions were added for the Üstün cultivars. Existing figures and captions for the first four are unchanged.

## Not changed
Measured data, seeds, settings, equations, the eligibility rules and the shared project modules.
