# Momotaro arm: hashes of frozen and submitted documents (append-only)

AI-maintained (Claude). SHA-256 of each document at the moment it was submitted, approved or frozen. Rows are only
added, never edited. Timestamps are private-repository commit times (GitHub push), not an independent registry.

| Date | Document | Status | SHA-256 |
|---|---|---|---|
| 12-08 | `docs/cultivar_session_brief.md` (repository root, v3, tag `cultivar-pipeline-v1` = b2e323c) | instructions in force | f8164b7d4f4fd7d765a0de39b9859bc75de80c23463263da9ca83d456d825b86 |
| 12-08 | `docs/momotaro_context_and_claims.md` | submitted for approval (hypothesis not yet written; **not the approved version**) | 0b0eb3ba5e5d9a3c202dcca35612badf4d39f0d040f56f8534bbab38cf2f4740 |
| 12-08 | `docs/momotaro_context_and_claims.md` revision 4 | **APPROVED (Phase 0)**: approved by the AI under the student's conditional delegation in chat ("you can refine it, look over it and then approve only if its research level for that phase"), after two independent AI reviews (revision 2: "does not meet"; revision 3: "meets after minor fixes"; all findings applied in revision 4). The student has not yet read it personally. Binding from this commit; Phase 1 may start | f1eea4d5702e646167d8df327e66cb6b89451f61171fa8bcdf0d21799dedf789 |
| 12-08 | `docs/momotaro_search_protocol.md` | frozen before the Phase 1 search | 3fbd96cf830aeab20ed5af91796ce476bc151bf76115886945b26d9392ac4f45 |
| 12-08 | `docs/momotaro_cultivar_group.md` | adopted before any test-paper metadata was reported | b1bb92b1a532e71bdae04755ea3ca486c979a58c2e99588633e88b39a71b0ac3 |
| 12-08 | `docs/momotaro_protocol_DRAFT.md` | **hashed at NO-GO** as it stands (brief `<data_rules>`); not frozen; a restart may not be re-planned around data seen since | 39f95b2ba3cf384d1dcb3f7f11fa8d9e426296ad7cad4a2aa7c0f220f6b647d2 |
| 12-08 | `docs/momotaro_inventory.md` | **hashed at NO-GO** as it stands (brief `<data_rules>`); not frozen; a restart may not be re-planned around data seen since | 774e03acf083d711f5c060a646c114c3540e63785124171a0236533d53474479 |
| 12-08 | `data/inventory/momotaro_inventory.csv` | **hashed at NO-GO** as it stands (brief `<data_rules>`); not frozen; a restart may not be re-planned around data seen since | 12e552221611955ed66339e15ab23de8c62a95b2013de9140c89d517338f493f |
| 12-08 | `data/inventory/momotaro_screening.csv` | **hashed at NO-GO** as it stands (brief `<data_rules>`); not frozen; a restart may not be re-planned around data seen since | 3f4e06fdc86f67dd6033a4e4bfc571aba1af38b77240271ac4ec2e23a0804980 |
| 12-08 | `data/inventory/momotaro_clusters.csv` | **hashed at NO-GO** as it stands (brief `<data_rules>`); not frozen; a restart may not be re-planned around data seen since | ac148609c88753b86c9f1b696002eb6de808cba40cd8457ed7754bb753ef1aba |
| 12-08 | `data/inventory/momotaro_duplicates.csv` | **hashed at NO-GO** as it stands (brief `<data_rules>`); not frozen; a restart may not be re-planned around data seen since | 3408aad26d07018daddac75a76da8bde7af806cf9d87b1451c11ef64dab47ff5 |
| 12-08 | `data/inventory/pointcounts.csv` | **hashed at NO-GO** as it stands (brief `<data_rules>`); not frozen; a restart may not be re-planned around data seen since | 940ab68d713bc544fc36c0eb045762d1d5bd1ad5ff1d139cf327bb8c778172c6 |
| 12-10 | `docs/momotaro_protocol_FROZEN_20261210.md` | **FROZEN protocol** (approved by the student 12-10) | 76180f41e5736b1fda269c825250fe3e1754ff89209f90f60a5475a279060759 |
| 12-10 | `docs/momotaro_test_clusters.md` | **FROZEN test list** (with the protocol) | 4c213d6cd582c8d28eada2843996dd3a27197fc7bb8b18b71ec7c017ea94c00c |
| 12-10 | `docs/momotaro_protocol_DRAFT.md` | draft revision 9 as frozen (source of the frozen copy) | 6739cef895cc7dcfea8b31259916e3f5aa2bce89a96a78baf2ca1816bc50da96 |
| 12-10 | `docs/momotaro_hypothesis_STUDENT.md` | hypothesis file at freeze: not yet written (logged deviation) | 2f25611a25f7eabdb4684b88999cbae52d67b777e283a6658c6edc0c46e52c7c |
| 12-10 | `docs/momotaro_sealed_digitisation_rules.md` | sealed digitisation rules, written before any external value was digitised | (in git, commit ec7f87e) |
| 12-10 | sealed `passA\GIF06-F2-CTRL.csv` (12 rows) | sealed pass A (main session saw only this hash) | da9ec151b12dea1a8529506c89c18c1e41f679d70ed97124a25378165dd4c628 |
| 12-10 | sealed `passA\MIE01-F5B-NA25.csv` (14 rows) | sealed pass A | 93e5b972186da8aa9eb2eea356b527cc63faf5502d4874d8788264a6bd9a06aa |
| 12-10 | sealed `passA\calibration_GIF06-F2-CTRL.json` | sealed pass A axis calibration | 4f42c715e11459a0092425c082d9ba4fed209c519643c0d8543c3bd2d09cc960 |
| 12-10 | sealed `passA\calibration_MIE01-F5B-NA25.json` | sealed pass A axis calibration | 0e4506e79fd8d29a0c14f08c352e0af7295dd1b0f2b99e1dbac01b36c5663051 |
| 12-10 | sealed `passB\GIF06-F2-CTRL.csv` (13 rows) | sealed pass B | 080d1c761402e3d872c07070507813a428aaadf73a6336e5e1137e8430ff4d61 |
| 12-10 | sealed `passB\MIE01-F5B-NA25.csv` (14 rows) | sealed pass B | cd8cfbf3ebafcd362cc2352b8576d8f3196ffaae50ff23d118bbc15b56fb8372 |
| 12-10 | sealed `passB\calibration_GIF06-F2-CTRL.json` | sealed pass B axis calibration | 46ff2d9b863706eaad92235cced19089788ea0457cf32c68b2e334a1a0777d43 |
| 12-10 | sealed `passB\calibration_MIE01-F5B-NA25.json` | sealed pass B axis calibration | 9120bb8ce7377c395ad9171920e5c3645598fa6d73e95d6a035d99ae6691ffdc |
| 12-10 | sealed `pass4\disputes.csv` (1 row) | comparator's dispute list | ca1f02587fb538f3d33cda0f301a3563ae67245d25174924a3570369a084b0b5 |
| 12-10 | sealed `pass4\GIF06-F2-CTRL_pass4.csv` (0 rows) | pass 4: disputed marker absent | 07f91289a86a58a992f0313c48265f716c0a7674465cc1190f3798bd9d69a40b |
| 12-10 | sealed `final\GIF06-F2-CTRL.csv` (12 rows) | **FINAL sealed test series** (after pass 4) | a7895696821ebf060c31158bb8379e72e30ca2fd5f335f52b66764b361903872 |
| 12-10 | sealed `final\MIE01-F5B-NA25.csv` (14 rows) | **FINAL sealed excluded series** (shown only, X3) | 305d85410ada561c6091916b895f202d3072af0544a943b5669eb66e50ec79d3 |
| 12-10 | sealed `final\agreement.json` | final agreement statistics (after pass 4) | 0b4eda0c4c8916dcb719933da7c69e85e3c7ea6cb161e59dad321ca9dbd528ca |
