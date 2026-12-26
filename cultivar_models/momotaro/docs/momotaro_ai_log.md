# Momotaro arm: AI-use log

AI-maintained (Claude). Purpose: let the student complete an AI prompt log (ISEF Form 2A style) and state exactly
which parts of this arm the AI wrote and how each was checked. The student's own-words materials (hypothesis,
research plan, abstract, poster, conclusions, bibliography) are not written by the AI; the AI provides scaffolds,
numbers and verified source lists only.

## Documents

| Date | File | Written by | How it was checked |
|---|---|---|---|
| 12-08 | `docs/momotaro_context_and_claims.md` (all except section 6) | AI (Claude Opus 5.5), from the session brief v3, the next-two-cultivars report and the Momotaro inventory note | Checked against the brief's Phase 0 requirements and the Momotaro cultivar block; Gwanpua citation checked against the PDF's first page (authors Gwanpua, Qian, East; Postharvest Biol Technol 136 (2018) 12-22). Needs the student's review. |
| 12-08 | Claim page revisions 2-4 | AI, after two independent AI reviewer subagents (given the page and the brief, not this session's conclusions) | Review findings and fixes in the deviations log; approval by the AI under the student's delegation, recorded in the hashes file |
| 12-08 | `docs/momotaro_hypothesis_STUDENT.md` (hypothesis) | **the student** (not yet written; the AI wrote only the instructions at the top) | — |
| 12-08 | `README.md`, `docs/momotaro_STATUS.md`, `docs/momotaro_deviations_log.md`, `docs/momotaro_protocol_hashes.md`, this file | AI | Records only. |
| 12-08 to 12-10 | Inventory, search protocol, digitisation rules, test-cluster list, protocol drafts and the frozen protocol (`docs/momotaro_protocol_FROZEN_20261210.md`) | AI, with independent AI reviewer subagents for each revision | Reviews and fixes in the deviations log; frozen file hashed (`docs/momotaro_protocol_hashes.md`) |
| 12-08 to 12-13 | Digitised development data (`data/development/`) | AI subagents, two independent passes, then a merge | Per-point agreement and disputes in `data/development/final/agreement.json`, `disputes.csv` |
| 12-10 to 12-15 | `docs/momotaro_evaluation_report.md`, `docs/momotaro_threshold_derivation.md`, `docs/momotaro_phase6_diagnosis.md` | AI | Numbers read from the result files named in each section; two independent referee checks (`docs/reviews/`) |
| 12-11 to 12-13 | Research reports in `reports/` and notes in `research_notes/` | AI (deep-research subagents, then a report-writer subagent) | Sources are linked in each report; papers on the do-not-read list were not opened |
| 12-12 to 12-15 | Model-IT 2027 abstract D (`docs/model_it_abstract_D_v5_DRAFT.md`, v5.6) | **AI-drafted at the student's request**; the student edited and submitted it (15 Dec) | Two independent fact-checks, a humanizer read and a committee-style referee review (`docs/reviews/`); every number traced to a file (`docs/momotaro_evidence_pack.md`) |
| 12-13 to 12-15 | Scorer reviews (`docs/reviews/review_2026121*_score_external*.md`) | AI reviewer subagents given the code and the protocol, not this session's conclusions | Findings acted on before hashing; final review 12-15 |
| 12-26 | `docs/momotaro_evidence_pack.md`, `results/phase10/` (parameter table, four figures), `docs/momotaro_modelit_paper_SCAFFOLD.md` | AI | Built by `evaluation/phase10_products.py` from saved results; figures inspected after rendering; numbers cross-checked against the fact-checks |

## Code provenance

All code in this arm was written by the AI (Claude Opus 5.5) in this session unless stated otherwise. SHA-256 values are
for the files hashed before the external check (`results/external/SCORER_HASHES.json`, CRLF normalised to LF).

| File | Origin | AI-generated portions | Tests |
|---|---|---|---|
| `momotaro/model.py` | written 12-08 to 12-10 on top of the shared simulator below; SHA-256 e003a7d7...102b | all | `tests/test_model_parity.py` |
| `momotaro/fit.py` | written 12-10 to 12-13 (frozen fit, profiles, random-effect options); SHA-256 d2bad136...355b | all | `tests/test_fit_synthetic.py`, `test_time_re.py`, `test_maturity_re.py`, `test_shift_re.py`, `test_lot_clock.py`, `test_laplace_re.py`, `test_aghq.py`, `test_profile_curve.py` |
| `momotaro/data.py` | written 12-10; SHA-256 59e2359d...e6eb | all | `tests/test_loader_lock.py` |
| `momotaro/score.py`, `momotaro/sitar.py` | written 12-10 to 12-13; SHA-256 291a6940...2728 and 79c23c4f...ccbc | all | `tests/test_sitar_parity.py`, `tests/test_score_external.py` |
| `momotaro/recovery.py`, `predict.py`, `sampler.py`, `checks.py`, `merge_dev.py` | written 12-10 to 12-13 | all | `tests/test_predict.py`; `evaluation/test_sampler.py` |
| `model/ailsa_craig/*.py` (shared simulator and baselines) | written by the AI in the Ailsa Craig arm (branch `ailsa-craig-tomato`), reused unchanged; SHA-256 values in the hash file | all | Ailsa Craig simulator tests |
| `evaluation/score_external.py` | written 12-13 to 12-15 from the frozen protocol alone; SHA-256 54c0071c...9ae6 | all | `tests/test_score_external.py`: 12 of 12 pass (12-15) |
| `evaluation/*.py` (studies, diagnostics, Phase 6/7, Phase 10) | written 12-10 to 12-26 | all | each writes its rows to `results/`; exploratory scripts are labelled in their docstrings |

## Models and agents

- Main session: Claude Opus 5.5 (Claude Code desktop app), started by the coordinating session ("Synthetic Data").
- Subagents (same model family) for digitisation passes, literature search, deep research, fact-checks, referee and
  scorer reviews. Reviewers were given code, protocol and outputs, not this session's conclusions.
- No AI tool generated or altered any measured value; digitised points come from published figures, and fitted or
  simulated numbers come from the code above.

## Prompts

The session was started by the coordinating session with the brief `docs/cultivar_session_brief.md` v3 and the
student's two adjustments (folder layout, branch). The student's later messages in this session: "continue from where
you left off and remember to commit the newest versions to GitHub repeatedly"; "you can refine it, look over it and then approve only if its research level for that phase" (2026-12-08).

Since 12-08 the student's chat messages are not copied into this file, because the repository is public. They stay
in the Claude Code session transcript, from which the student can export them for an AI prompt log. What each message
led to is recorded in the deviations log (decisions, with the reason) and in `docs/momotaro_STATUS.md`. Decisions the
AI made itself under the student's standing instruction to choose methods and log why are one row each in the
deviations log.

