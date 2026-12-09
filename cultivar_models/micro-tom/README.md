# Micro-Tom arm of the tomato ethylene transfer

AI-written (Claude), 2026-12-08. One cultivar's arm of the project that transfers the Gwanpua, Qian & East (2018)
avocado ethylene model to tomato. Ailsa Craig was done first (branch `ailsa-craig-tomato`); this arm repeats the
pipeline for **Micro-Tom**, with every rule fixed before the data or results it governs are seen. A sister arm
(`cultivar_models/momotaro/`) runs separately and independently.

## Where things are

| What | Where |
|---|---|
| Status, resume point, what waits on the student | `docs/micro-tom_STATUS.md` |
| Claim page (question, domain, outcome wording) | `docs/micro-tom_context_and_claims.md` |
| Every departure from plan, logged before it runs | `docs/micro-tom_deviations_log.md` |
| Hashes of approved/frozen documents | `docs/micro-tom_protocol_hashes.md` |
| AI-use log and code provenance | `docs/micro-tom_ai_log.md` |
| Protocol, test-cluster list (later phases) | `docs/micro-tom_protocol_*.md`, `docs/micro-tom_test_clusters.md` |
| Code (Python package) | `micro_tom/` (scripts add `cultivar_models/micro-tom` to `sys.path` first) |
| Development data / results / tests | `data/`, `results/`, `tests/` |
| Sealed test data (outside the repo, git-ignored, never read by the main session) | `D:\Connor's_Drive\Codex_Editing\sealed\micro-tom\` |

Instructions: `docs/cultivar_session_brief.md` (repository root), v3, tag `cultivar-pipeline-v1`, Micro-Tom block.

## How to resume

Read `docs/micro-tom_STATUS.md`. Run Python as
`C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I` with
`D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages` inserted into `sys.path`.
