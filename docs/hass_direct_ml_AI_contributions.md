# AI contribution record: Hass direct-ML work (`model/hass_direct_ml/`)

AI-written (Claude), 7 Dec 2026, for gap 9 of `reports/Hass ML research grade review.md`. This is a factual record,
**not** the disclosure text for a paper. Journals and student venues expect the student to write the Methods and
conclusions themselves (ICMJE; Elsevier's 2026 generative-AI policy; JEI and ISEF-style rules, see
`research_notes/Hass ML research grade review/`). The student should check every row.

## Tools

- **Model.** Anthropic Claude (Claude Code desktop app): Claude Opus 5.5 (`claude-opus-5-5`) until 26 Dec 2026, then
  Claude Opus 5.6 (`claude-opus-5-6`).
- **How it was used.** One coding agent, plus subagents used as auditors and literature researchers. All of them are the same model family.
- **Labels.** AI-written code and documents carry "AI-written (Claude)" in their header or commit message. Commits made by the agent end with a Co-Authored-By line for Claude.

## Who did what

| Task | Done by | Evidence | Checked by the student? |
|---|---|---|---|
| Research questions and direction ("apply ML directly to the Gwanpua model", Hass headline, tomato second) | Student | Memory and goal notes; chat requests | n/a |
| Choosing each next study ("do what's best", "plan Study 3c", "continue refining") | AI proposed; student approved in chat | Chat; STATUS file | n/a |
| Protocols, decision rules, kill criteria, amendments, deviations | AI | `protocol*.json`, `deviations*.json` | **Not yet** |
| All analysis code (simulators, NPE, emulators, samplers, diagnostics, scores) | AI | `*.py` headers | **Not yet** |
| Running computations | AI, on the student's laptop | logs, `REPRODUCE.md` | No |
| Digitising Eaks 1978 (two independent passes, A and B) | AI agents | `data_eaks1978/` | **Not yet** (gap 18: a blind hand-digitised subset is needed) |
| Assembling the published Gwanpua, Eaks 1983 and Cranfield data | AI, from published sources | data READMEs and provenance files | Partly |
| Code and result audits ("double critique") | AI subagents (an AI adversarial audit, not independent review) | `results_*/review_*.md`, README critique sections | No |
| Literature research and reports | AI subagents | `reports/`, `research_notes/` | Partly |
| README, SUMMARY and STATUS text | AI | files | Partly |
| Interpreting results for a paper, Methods text, conclusions | **To be done by the student** | | |

## What a human still has to do before any submission

1. **Re-run.** Re-run `verify_hashes.py` and at least one full study (for example `study3m.py`) from `REPRODUCE.md`, and confirm the saved numbers. A teacher or mentor is ideal.
2. **Hand-digitise.** Blind-digitise a subset of the Eaks 1978 points and compare them with digitisations A and B.
3. **Read the code.** Read and be able to explain the core code of any study that will be reported: the model ODE in `barrels.py`, the scoring in `p0_scorecard.py`, and the forecasting in `study3m.py`.
4. **Write.** Write the Methods disclosure (tool, version, what AI did, what was verified) and all conclusions in your own words.
5. **Get a human review.** Ask one human with statistics or modelling experience to review the methods. The AI audits do not count as this.
