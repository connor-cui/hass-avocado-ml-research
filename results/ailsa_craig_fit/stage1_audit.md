# Stage 1 audit: triple verification of the Ailsa Craig data (2026-12-02)

Verdict: **PASS**. Data frozen for fitting: `data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv`,
SHA-256 `2DC772B5FE2985B90DCD89BF397AFC406F4F3A876620FF1AD5A46B5F454CA016` (350 rows, 64 series).

| Check | Scope | Result |
|---|---|---|
| Pass 1: digitiser overlay QA | all 64 series | done when digitised (overlays in `digitised/`) |
| Pass 2: blind independent re-digitisation | 12 development + test-A papers, 21 series | all OK: median absolute difference 0.000-0.100 uL/kg/h, no point over max(2 x tolerance, 5% of peak, 0.15) (`verification/pass1_vs_pass2.csv`). MA16 MG2/MG3 could not be re-digitised blind (vector-only supplement, no renderer); kept on exact vector values plus text check. |
| Pass 3: values, units, time axes, error types, treatment, completeness vs paper text | same 12 papers | no wrong value or conversion; 6 metadata corrections applied (WU26 assay, LI20 refresh 12 h, ITO21 temperature inferred, CHY24 wording, BAR12 error bars, MA16 note); 88 logged changes, backups kept (`verification/stage1_corrections_log.csv`, `verification/pre_correction_backup/`). |
| Feature completeness | same 12 papers | SAL07 CO2 production (same fruit) extracted; LI20 stage CIELAB colour extracted (`verification/pass3_extra_features/`). No AC paper has colour over time on the same fruit as a detached ethylene series. |
| Digitisation error floor | literature check | 3% of value plus max(point tolerance, 1% of full scale) in quadrature; doubled for line-only/hidden/low-resolution points; 0 for table values. |

Open items carried forward (do not block Stage 2):
- SAL07 y-axis label conflict: values below ~2 uL/kg/h uncertain by about +/-0.6-2.
- YOK09 Fig 3 on-vine WT series not digitised (test set B only).
- GAM20 control = filled circles, confirmed by the blind pass (best match) and by the text (1-MCP peak delays).
