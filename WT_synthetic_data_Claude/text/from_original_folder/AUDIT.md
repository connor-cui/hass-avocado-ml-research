# WT Gaussian generator — three completed review cycles

Reviewed and executed locally on 29 October 2026 using the project's existing
`.venv` (Python 3.12.14). Open `Gaussian_Noise_WT.ipynb`, select that kernel and
choose **Run All**. All four code cells have saved successful outputs.

## 1. Scientific review

Compared the existing Gaussian notebook with the supplied augmentation guide,
pp. 4–5. Both use multiplicative normal errors, equivalent to additive Gaussian
noise whose SD is proportional to the observed value. Kept the original 5%
assumed setting and 2,000 copies of each source day. The guide's 2% example is
not experimental tomato uncertainty.

Checked the pinned 536-observation Integrated Data export, its source ledger,
stable IDs and row metadata. Inspected the older supplied workbooks; they are
earlier editions, so their values do not override the verified export. Reviewed
all 52 tomato series through their existing eligibility and source records.
Four verified untreated, intact postharvest WT/control series qualify for this
specific comparison:

| Output | Experiment | Source days | Rows |
| --- | --- | --- | ---: |
| `synthetic_data_18.csv` | Rojito, turning stage, nominal 20 ± 2°C, open-box control | 0, 3, 6, 9, 12 | 10,000 |
| `synthetic_data_42.csv` | Micro-Tom WT, mature-green, untreated 20°C | 0, 7, 14, 21, 28 | 10,000 |
| `synthetic_data_53.csv` | Ailsa Craig WT, mature-green, no 1-MCP, 24°C | 1, 2, 3, 4, 5, 7, 9, 11, 13, 15, 18, 20 | 24,000 |
| `synthetic_data_54.csv` | Cherry control, cultivar unreported, mature-green, 25°C | 0, 3, 5, 7, 9 | 10,000 |

Checked the relevant retained primary-source text: Yokotani 2009 Fig. 5,
Wang 2017 Fig. 2, Mitalo 2023 Fig. 1D and Salas-Sanjuán 2023 Fig. 2.
Retained their original time origins, stages and nominal temperatures. The
cherry clock begins after the 24-hour air-control period. Ailsa Craig nL/g/h
and µL/kg/h are numerically equivalent; no concentration-to-rate conversion
was attempted. Values remain approximate figure-derived observations.

These four papers report SE, but numerical SE/SD values are not available in
the verified table. All four therefore remain unsupported for experimentally
calibrated measurement-uncertainty generation. Their outputs are explicitly
**assumed-noise sensitivity experiments**. The setting also does not estimate
digitization error or between-fruit variability.

Checked the buffer injection described in the retained 2021 Micro-Tom/Sweet
Grape paper and the water injection in Mou 2016. Those conditional controls
were excluded because injection differs from the untreated scope. Their low
emissions were retained in the review, not rejected for being small.
`series_review.csv` records every selection decision and its original reason.

Read the tomato and final Hass reference implementations without changing
their equations or calibration arrays. In particular, the protected model
keeps cherry emissions `[0, 1, 11, 29, 10]`, while this new notebook uses the
verified source correction `[0, 1, 11, 28, 8]`. This task does not refit the model.

## 2. Simplicity and equivalence review

Reviewed the four code cells line by line. Generation is one vectorized loop
over four experiments; there are no classes, custom helper functions, project
module imports, ODE simulations or hue generation. The other code loads and
checks source records, exports tables, and makes two diagnostic figures.

Executed the original Gaussian code on its unchanged five-point common input.
Injecting exactly its emission noise draws into the new generation cell gives
**bitwise-identical emission output**. With ordinary seeded sampling, sequences
differ: the original consumes paired emission/hue draws; the new code consumes
emission draws alone. Checked both actual outputs' means and sample SDs against
the common noise law at every day; all checks passed. No claim of identical
default random sequences is made.

Checked exact zero-noise behavior, zero-emission preservation, rejection of
invalid counts/scales/seeds, and explicit failure for negative draws under a
large noise setting. No clipping or resampling occurs. Resetting
`synthetic_data` before generation prevents a failed run from exposing an old
in-memory table as current.

Refinements after review: normalized the snapshot's header encoding without
changing values; fixed a harmless missing-value CSV comparison warning;
made legend markers readable; labeled the actual recorded days and Rojito's
temperature range. Reran the complete notebook after these corrections.

## 3. Final execution and output review

Executed the complete notebook in fresh kernels from both its own folder and
the project root using `scripts/run_notebooks.py`. No installation, trust-setting
change or original-source edit was needed. Reopened every CSV and the manifest.
Checked all 54,000 rows for parent IDs, series/study IDs, replicate membership,
unchanged source values/days, units, correct SD, finiteness and nonnegativity.
All 27 source-point mean/SD checks passed. Inspected both rendered figures;
the plot captions explain how to read their clouds and relative-error histogram.

Two successive final full runs produced **byte-identical CSVs, PNGs and dataset
manifest**. The notebook also checks exact in-memory seeded replay for each
series. `verification.json` records the numerical checks and output hashes.

Verified compatibility with the existing eight-column input contract through
an explicit column mapping: ppm, reported SD and image remain missing, and
the assumed noise SD stays in its own diagnostic column. Also checked the
current real-data predictor/target schema. This proves tabular compatibility,
not that a heterogeneous WT collection can be fed unchanged into the existing
25°C cherry-only mechanistic calibration. No extra model was trained.

For future evaluation, split real publications before choosing synthetic
training descendants. Parent mean and noise SD are diagnostic columns, not
predictors; both would reveal the response. Test on held-out real observations.

Compared the before/after hashes and file inventory of 230 existing project,
model, detector, generator, paper, dataset and audit files: unchanged. The
original `synthetic_data/` directory is preserved. Exactly one new generator
notebook was created. The development builder and one-off test harness are
under `tmp/wt_gaussian_20261029/`; all usable outputs are in this folder.
