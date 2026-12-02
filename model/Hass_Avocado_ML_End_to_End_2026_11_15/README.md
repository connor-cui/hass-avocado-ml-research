# Hass avocado ML: end-to-end research pipeline (Phase 5, 2026-11-15)

**Start with [START_HERE.md](START_HERE.md).**

One launcher, `run_pipeline.py`, runs the full development workflow. It reuses the verified Phase 4
implementation in `../Hass Avocado ML/research_phase_4_2026_11_14` (read-only). The workflow runs:
integrity → data compatibility → grouped splits → training-only synthetic generation and nested fitting →
blind real-holdout evaluation → leakage verification → freeze → external fixture → figures → report.

```powershell
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py run --profile grouped-development
```

* Latest run: `results/LATEST_RUN.json`. Report: `results/<RUN_ID>/report/REPORT.md`.
* Science docs: `research/`. Configuration: `config/`. Tests: `run_pipeline.py test`.
* Independent-harvest confirmation is **blocked**: no compatible untouched dataset exists. See
  `data/external_candidates/`.
