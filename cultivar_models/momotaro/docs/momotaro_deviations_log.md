# Momotaro arm: deviations and analysis log

AI-maintained (Claude). Every new method, analysis or departure from the brief gets a row **before it runs**, labelled
pre-planned, pre-planned adaptation, repair, post hoc or exploratory. Rows are never deleted; corrections are added as
new rows.

| Date | Item | Label | Plan (brief) | What changed and why |
|---|---|---|---|---|
| 12-08 | Folder layout | pre-planned adaptation (student instruction, relayed by the coordinating session) | Brief: code in `model/momotaro/`, data in `data/experimental/momotaro/`, results in `results/momotaro_*/`, docs in `docs/momotaro_*`, tests in `tests/test_momotaro_*.py` | Everything this arm creates goes under `cultivar_models/momotaro/` (package `momotaro/`, `data/`, `results/`, `tests/`, `docs/` with the brief's file names, plus `README.md`). Unchanged: shared code from `model/ailsa_craig/` (never edited), the sealed folder `D:\Connor's_Drive\Codex_Editing\sealed\momotaro\`, the pooling protocol in the main folder's `docs/`. |
| 12-08 | Branch name | pre-planned adaptation (student instruction) | Brief: branch `momotaro-tomato`, push `origin momotaro-tomato` | The app named the worktree branch `claude/momotaro-054e9b`; it is the arm's branch. Push with `GIT_TERMINAL_PROMPT=0 git push -q -u origin HEAD`. |
| 12-08 | Start point check | pre-planned | Brief/task: reset to `cultivar-pipeline-v1` only if the tag is not an ancestor | `git merge-base --is-ancestor cultivar-pipeline-v1 HEAD` succeeded (HEAD 0d10634, a STATUS-only commit after the tag), so no reset was run. |
| 12-08 | Phase 0 claim page drafted | pre-planned | Brief Phase 0 | `docs/momotaro_context_and_claims.md`; waits for the student's approval and hypothesis sentence. |
