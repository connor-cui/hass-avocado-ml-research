# Hass direct-ML work: status and resume point

AI-maintained (Claude). Updated and committed with every change so any session or device can see where work
stopped. Branch: `main` (committed with `scripts/hass_commit.sh` while a tomato session holds the shared
working tree on `ailsa-craig-tomato`). Folder: `model/hass_direct_ml/`. Full write-up: its `README.md`.

## Also in progress (6 Dec)

Literature review and method plan requested by the user (deep research). Part 1 (audit) done: `reports/Hass ML methods audit.md` (24-item action list). Brief written with instant-prompt (`docs/hass_method_search_brief.md`). Pass 2 (method combinations / new methods) running: notes in `research_notes/Hass ML new method combinations/`, report will be `reports/Hass ML new method combinations.md`.

## Current task: Study 2c (design-conditioned neural posterior estimator, out-of-study test)

Protocol `protocol_2c.json`, hash in `prerun_hashes_2c.json`, pushed 2 Dec 22:06 (`75641d9`) before any
simulation or training. Test study: Eaks 1983 Hass (5 eligible series), never used in this folder.

| Step | State | Output |
|---|---|---|
| Protocol written, hashed, pushed | done | `protocol_2c.json` |
| Simulator + design features | done | `design_sim.py` |
| Simulation bank (250,000 runs) | cut off by session ends on 2 Dec and 5 Dec; 6 Dec: made resumable (chunk cache in `artifacts/simbank_2c_chunks/`); found a simulation that never finished and stalled the run, so added a solver work cap (`deviations_2c.json`); relaunched detached, 2 workers. Progress: count files in that folder (100 = done) | `simbank_2c.py` -> `artifacts/simbank_2c.npz` |
| Amendment 1 (secondary checks from the literature audit), hashed before training | done 6 Dec | `protocol_2c_amendment_1.json`, `study2c_secondary.py` |
| Train network, SBC, hash and push weights (freeze) | pending | `study2c_train.py` -> `results_study2c/` |
| Apply frozen network + exact MCMC reference on Eaks 1983 | pending (only after the frozen weights are pushed) | `study2c_test.py` -> `results_study2c/test.json` |
| Secondary checks (after test) | pending | `study2c_secondary.py` -> `results_study2c/secondary.json` |
| Double independent critique, fixes | pending | |
| README / SUMMARY update, final metrics | pending | |

## How to resume

1. Look at the table: run the first step that is not done (commands: `cd model/hass_direct_ml` then
   `../../.venv_dl/Scripts/python.exe -u <script>`; heavy jobs one at a time, the machine has about 1 GB free).
2. Never run `study2c_test.py` before `results_study2c/mdn_2c.pt` and `train.json` are committed and pushed.
3. Commit after every change: `scripts/hass_commit.sh "message" <paths>`.

## Earlier studies (finished; details in the README)

1 UDE met (non-inferiority; fails unseen ethylene treatment) · 2 Gaussian NPE not met · 2b bounded mixture NPE met
(designed after 2 failed) · 3 emulator + hierarchical Bayes not met.
