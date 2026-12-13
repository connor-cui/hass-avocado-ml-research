# Protocol hashes (append-only)

Every frozen protocol, scoring script and frozen model file is recorded here with its SHA-256 and the commit that
contains it. Rows are only ever added, never edited or removed. Hashes are of the file content as committed
(`git show <commit>:<path> | sha256sum`), so Windows line-ending conversion in a working copy cannot change them.

## Test A protocol, frozen 2026-12-06

- Approval: the user, in chat on 2026-12-06 ("sure, but preserve every version"), replying to "Do you want to
  freeze and hash the test-A protocol now?". AI-prepared (Claude).
- Freeze commit (protocol and the frozen code): `04cc2514636f217fc137240079440480497ea30f`, committed
  2026-12-06T13:22:58-05:00, pushed to `origin/ailsa-craig-tomato` (remote head confirmed equal to this commit).
- Test-A ethylene values had not been opened by the AI at freezing (only metadata: series IDs, times, labs, origins).

| File | SHA-256 |
|---|---|
| `docs/ailsa_craig_testA_protocol_FROZEN_20261206.md` | `b1d1002701a09b2bc176e9f0c28f238ed785c46acf89131c64816ccc9014d2f9` |
| `docs/ailsa_craig_testA_protocol_DRAFT.md` (draft as of b3a243b, kept unchanged) | `598c0f19b281d9a513ae61c352a9553730c3fd6a1564b389ff79ef86e27f1764` |
| `results/ailsa_craig_fit/fit_qss_k15_lw_x4.json` (Gwanpua v2 parent, 4-lab primary fit) | `979964844a52b9caa6b7aaaaa96a926ab7e03cfc2046f8066d97da60459b495c` |
| `results/ailsa_craig_fit/fit_qss_k15_lw_x4_best_x.json` | `80b2411fe4074c05e1a6cfe884331abeae608ca91edc907e8f192cccff965be5` |
| `results/ailsa_craig_fit/fit_qss_k15_lw_scr.json` (same model, 5-lab sensitivity fit) | `8f3dad6607243208a154822eeb6aeab8233ec326a9a341c81808bf2d4899e805` |
| `results/ailsa_craig_fit/fit_qss_k15_lw_scr_best_x.json` | `a67cccc277335816fea7f713d4e01c5ae552d5f1a0c7620f2a6e9f57ac688a53` |
| `model/ailsa_craig/fit_ac.py` | `a7df8a362e300294feade3ad5b341487b2b5025a12f554b2d9fb4edbb53166e2` |
| `model/ailsa_craig/evaluate_ac.py` | `799bca4ea1afbf88d4a884077779bacb335e85095885be7f782f6141b99a7806` |
| `model/ailsa_craig/simulate_ac.py` | `a60a52d04360da07740dd4b2596006a2eff0478871e0abe4a3d8dfca237638cd` |
| `model/ailsa_craig/baseline_meancurve.py` | `502197707571f0f20a2a4d24bf297efc7a5525de1ee93a7a80f28617619b3f8b` |
| `model/ailsa_craig/baseline_funcmean.py` | `bb28e575f299823c71f0296911b0e46411131f9f8912239142bed4a55b904d55` |

Earlier draft versions (unchanged copies, `docs/protocol_versions/testA/`): 1d716e2 (12-04), 9e65edc and c285ebd
(12-05), 08f3056 and b3a243b (12-06).

Verify on scoring day:

    git checkout 04cc2514636f217fc137240079440480497ea30f
    git show 04cc251:docs/ailsa_craig_testA_protocol_FROZEN_20261206.md | sha256sum

Pending (append below when done, before scoring): the test-A scoring script, written from the frozen protocol
alone, with its SHA-256 and commit.

## Test A scoring script, recorded 2026-12-06 (before any scoring)

- Written after the freeze from the frozen protocol alone (AI-written, Claude); test-A ethylene values not opened
  (only metadata: IDs, times, time origins). Independent review against the protocol before hashing; all findings
  applied. Development-only dry run: `results/ailsa_craig_testA/dryrun_dev/` (in-sample code check, not a result).
- Script commit: `5e806a826f7a981ce0962f9c5847da59f5c73ff1` (descends from the freeze commit 04cc251; the frozen
  code, fit and data files are unchanged since the freeze, and the script verifies this before scoring).
- Clarification of protocol step 1: 04cc251 does not contain the script, so on scoring day check out the script
  commit (or a later commit that leaves the hashed files unchanged) and let the script verify every hash.

| File | SHA-256 |
|---|---|
| `model/ailsa_craig/score_testA.py` | `c82747fb21b9271b85b2b89ceb337a1ea77b11d75d1aa824ec7078c71938ede5` |

Scoring command (run once; it takes and commits a lock before reading test A):

    python -I model/ailsa_craig/score_testA.py --score-test-a


## Late record, added 2026-12-07 (after test A was scored): data hash and prior-exposure disclosure

AI-written (Claude), after the research-grade audit. Nothing above is edited; this section only adds.

- **Data file hash, recorded late.** The plan (`docs/ailsa_craig_fit_plan.md`, Stage 1 step 4) said the hash of
  `Ailsa_Craig_Integrated.csv` would be recorded at freezing. It was not. Computed now with
  `git show <commit>:data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv | sha256sum`; the committed file is
  identical at every relevant commit, and its last change is 6f3bacb (2026-12-05, before the freeze):

| Commit | Role | SHA-256 of `data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv` |
|---|---|---|
| 04cc251 | protocol freeze | `3b281c28ad0454093451156a048207e1ef7b1badd68634e0c350f9ac215c5703` |
| 1fd0935 | HEAD when scored | `3b281c28ad0454093451156a048207e1ef7b1badd68634e0c350f9ac215c5703` |
| a2c8d00 | scored outputs saved | `3b281c28ad0454093451156a048207e1ef7b1badd68634e0c350f9ac215c5703` |

  Because the hash was recorded after scoring, it shows the data did not change; it is not a pre-registered
  commitment. The scoring script separately checked the data folder against 04cc251 before scoring.
- **Prior exposure, corrected disclosure.** The lines above say test-A ethylene values had not been opened by the AI.
  That is true for the sessions that wrote the protocol and the scoring script and fitted the models. It is not
  true of the project as a whole: the test-A curves were digitised by AI agents, and on 2026-12-05 AI auditor
  sub-agents re-measured every extracted point, test-A series included, against the source figures
  (`docs/ailsa_craig_protocol_screen.md`, "Result (2026-12-05)"). The values were therefore seen during data
  checking, before the freeze, though not used in model choice. A reader should weigh test A as pre-registered
  with disclosed prior exposure of the data checkers (Weston et al. 2019, doi:10.1177/2515245919848684).

## Test B: protocol freeze (2026-12-12)

Frozen at commit `224fa30` after the student's approval in chat (2026-12-12). Hashes are of the committed bytes,
reproducible with `git show 224fa30:<path> | sha256sum`. They fix the protocol, the sealed-search protocol and the
candidate list as they stood at the freeze, before any test-B value was opened (none has been: the search recorded
design facts only; `results/ailsa_craig_testB_search/exposure_log.md`).

| File (at 224fa30) | SHA-256 |
|---|---|
| `docs/ailsa_craig_testB_protocol_FROZEN_20261212.md` | `f146cffadebd6e2419a470063aacb2db3004ea8674d2b49443490a963a0be363` |
| `docs/ailsa_craig_testB_search_protocol.md` | `e95670904d25296fcbedc5b2f23b68084eb30d60c134b541682544664cf892bb` |
| `results/ailsa_craig_testB_search/candidates.csv` | `43fd0f14511ed033152e5c810c21ce0629933ac1a65911479103bbffc275643e` |
| `results/ailsa_craig_testB_search/clusters.csv` | `8a6ce6deed9f16b51e9dc87186675ac6e29a2b4f471f15e55ffde802f5488d21` |
| `results/ailsa_craig_testB_search/needs_access.csv` | `0e2b22efd8ed1a83c34b86d039a038f29416be55f767599fe920e952c7e572e0` |
| `results/ailsa_craig_testB_search/exposure_log.md` | `09324db7d34470d249a44bc8b77a71f468d7fc832ab8586f968bfa58edb335e1` |
| `results/ailsa_craig_testB_search/already_inventoried.csv` | `a4ee6e890a6388ec1f7e35b3a74ce6b9893ad45f5c16fbbe464f0c5694b689ac` |
| `results/ailsa_craig_testB_search/search_deviations.md` | `d9af826f921cdd8b2beac06522d4ccb77f76cfb8f9dbf4178d7143467039ab20` |

Next (protocol section 7): OSF registration of the frozen protocol and search protocol (the student's action;
embargo allowed) before step 2 (metadata re-screen), then 6-lab refits frozen by hash before any sealed digitisation.
The GitHub push of 224fa30 is the interim timestamp until the OSF registration exists.

### Test B: Amendment 1 (2026-12-12)

Written the same day as the freeze, before any test-B or test-C value existed or was opened and before the OSF
registration; one independent critique applied first. `git show 59d1c9c:docs/ailsa_craig_testB_AMENDMENT1_20261212.md | sha256sum`

| File (at 59d1c9c) | SHA-256 |
|---|---|
| `docs/ailsa_craig_testB_AMENDMENT1_20261212.md` | `d7f97af6c3b505d44b2f4cb3019d711126b6f83fb7d217a5a6bfecd2309d6e1f` |

### Test B step 3: frozen 6-lab fits (2026-12-13)

Step g of the step-3 plan. No test-B or test-C value opened. `git show <commit>:<path> | sha256sum` (LF-normalised).

| File | SHA-256 |
|---|---|
| `results/ailsa_craig_testB_step3/MANIFEST.json` | `7eb17e87a00bfe9b831bb236d7e945f9ba0b84b6c2b784610571bdeefb6ab0ec` |
| `docs/ailsa_craig_testB_step3_FROZEN_FITS_20261213.md` | `e2e2b99b927700a60db7b136c174439f4ebb8e85b4a992c4475980b51f735195` |

Any later refit is a logged deviation.
