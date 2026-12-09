# Momotaro arm of the tomato ethylene project

AI-written (Claude), 2026-12-08.

**What this is.** One cultivar arm of the project that transfers the Gwanpua, Qian & East (2018) avocado ethylene
model to tomato. Ailsa Craig was done first (branch `ailsa-craig-tomato`). This arm repeats the pipeline for
Momotaro, from data discovery to an end product, with every rule fixed before the data it governs are seen. A
parallel arm does Micro-Tom in `cultivar_models/micro-tom/` on its own branch; the two arms do not look at each other's
work. Momotaro has only one confirmed independent lab, so this arm may stop at its go/no-go after Phase 2.

**Where things are** (everything this arm makes lives in this folder):

| What | Where |
|---|---|
| Status, resume point, what waits on the student | `docs/momotaro_STATUS.md` |
| Phase 0 claim page | `docs/momotaro_context_and_claims.md` |
| Protocol (draft, then frozen copy) | `docs/momotaro_protocol_DRAFT.md`, `docs/momotaro_protocol_FROZEN_<date>.md` |
| Hashes of every frozen document | `docs/momotaro_protocol_hashes.md` |
| Test cluster list | `docs/momotaro_test_clusters.md` |
| Every departure from the plan, logged before it runs | `docs/momotaro_deviations_log.md` |
| What the AI wrote and how it was checked | `docs/momotaro_ai_log.md` |
| Code (Python package) | `momotaro/` |
| Development data | `data/` |
| Results | `results/` |
| Tests | `tests/` |

Sealed external-test data live outside the repository in `D:\Connor's_Drive\Codex_Editing\sealed\momotaro\`
(git-ignored); only their hashes are committed. Shared code is imported or copied from `model/ailsa_craig/`, which is
never edited.

**How to resume.** Read `docs/momotaro_STATUS.md` first. Session instructions: `docs/cultivar_session_brief.md` (v3,
tag `cultivar-pipeline-v1`) at the repository root, with the Momotaro values filled in.

**Running code.** Scripts add `cultivar_models/momotaro` to `sys.path` before `import momotaro`, and use
`C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I` with
`D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages` inserted into `sys.path`.
