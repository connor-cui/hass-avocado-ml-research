# Micro-Tom arm: AI-use log

AI-maintained (Claude, Opus 5.5 via Claude Code). Records which parts AI wrote, how each was checked, and where code
came from, so the student can complete an AI prompt log (ISEF Form 2A style). The student writes the hypothesis,
research plan, abstract, poster, conclusions and bibliography in their own words; the AI produces scaffolds, numbers
and verified source lists only.

## Documents

| Date | File | Written by | How checked |
|---|---|---|---|
| 2026-12-08 | `docs/micro-tom_context_and_claims.md` | AI draft; hypothesis sentence left blank for the student | Wording rules taken from the brief and the Ailsa Craig evidence ladder; DOIs cited (Gwanpua 2018, Cole 2010, Weston 2019, Su 2015) resolved on Crossref 2026-12-08 with matching title/authors/year; student approval pending |
| 2026-12-08 | `docs/micro-tom_context_and_claims.md` v2 and v2.1 | AI revisions | Two independent AI reviews of v1 (methods/statistics, cold read); every finding addressed and logged; both re-checked v2 (verdict: research-grade for Phase 0 after small edits); v2.1 applied those edits. Approved by the student's delegation, not by a human reviewer |
| 2026-12-08 | `docs/micro-tom_STATUS.md`, `_protocol_hashes.md`, `_deviations_log.md`, this file, `README.md` | AI | Records; hash recomputed from the committed blob |

## Prompts that started this arm

- Coordinating session's task message (2026-12-08): run the brief for Micro-Tom, with the folder and branch
  adjustments; stop at the Phase 0 claim page.
- Student (2026-12-08): "continue from where you left off and remember to commit the newest versions to github
  repeatedly so that you will remember where you left off from."
- Student (2026-12-08): "you can refine it, look over it and then approve only if tis research level for that phase" (delegated, conditional approval of the claim page).

## Code provenance

| File | Origin | Source file and commit | SHA-256 of source | Label |
|---|---|---|---|---|
| `micro_tom/inventory_search.py` | Written new by Claude (Phase 1) | — | `9a5d4ef583579aebfc85339b8ce78f61f39a5022c8959ec0706507f866c83a96` (at Phase 1 close, commit 691a967) | AI-written |
| `micro_tom/inventory_screen.py` | Written new by Claude (Phase 1) | — | `5f3cdbe0fd18d7e4becdbc732bb18d7b81b47229a550ce289bd2ab65ca1d0139` (at Phase 1 close, commit 691a967) | AI-written |
| `micro_tom/inventory_snowball.py` | Written new by Claude (Phase 1) | — | `0f1ed59965e1b2c65a03faf630351a38b288c09f0077a4fd1b816e4e9b215300` (at Phase 1 close, commit 691a967) | AI-written |
| `micro_tom/inventory_record_screen.py` | Written new by Claude (Phase 1) | — | `1c1c283136a070b63aea3a1e7a8597a8dc9115c9a7d2e3967d6cc478ae6c1a65` (at Phase 1 close, commit 691a967) | AI-written |
| `micro_tom/inventory_candidates.py` | Written new by Claude (Phase 1) | — | `adaf601ec1b496da7bbb478b3fcf7b312b743a1308d4ab3037b4a1de61d37c8e` (at Phase 1 close, commit 691a967) | AI-written |
| `micro_tom/inventory_build.py` | Written new by Claude (Phase 1) | — | `b01d5593c8540bbadbe0fbb5990f1e66f268003450beacfb6138426dbfdef2e3` (at Phase 1 close, commit 691a967) | AI-written |

### Phase 5-10 code (development; hashes at commit 8c1ac65, 2026-12-26 06:29 EST)

| File | Origin | Source file and commit | SHA-256 of source | Label |
|---|---|---|---|---|
| `model/micro_tom/__init__.py` | Written new by Claude (Phases 5-10) | first commit 6291cff | `f7026f4a6452ccbe82e63723535d1968f0d4ded14f9348615b245c6a648727d4` | AI-written |
| `model/micro_tom/avocado_parent.py` | Written new by Claude (Phases 5-10) | first commit 93d7600 | `1bf26b6d12d35fc2e8ac84c67fd40bd8d15d8f80839f4841a675548c147b4d3b` | AI-written |
| `model/micro_tom/baseline_sitar_mt.py` | Adapted by Claude from the Ailsa Craig SITAR baseline (header gives source hash) | first commit 87e1dec | `572bdb8f02b71ba6bed739754f6a91cc2a81e9b27e49e44b8adabf3e4b379dd2` | AI-adapted |
| `model/micro_tom/capacity_mt.py` | Written new by Claude (Phases 5-10) | first commit 3886a94 | `33c85e0552103a1517bec7aa1bcbe8a09031c12f78bdf4a59df471d2866924de` | AI-written |
| `model/micro_tom/data_mt.py` | Written new by Claude (Phases 5-10) | first commit 6291cff | `ad64c9f4677a8b73a454020abfc2548e0521f5dd570be4003f77a5f479f649f7` | AI-written |
| `model/micro_tom/diagnostics_mt.py` | Written new by Claude (Phases 5-10) | first commit 36e93c7 | `c5c1dfab612bfc5a9c548bb0f2697ddab25f2c52af9d3cf5d1e5c8fc837a6e86` | AI-written |
| `model/micro_tom/evaluate_mt.py` | Adapted by Claude from `model/ailsa_craig/evaluate_ac.py` (header gives tag) | first commit 87e1dec | `af2bb12819062d5ca891845d78c798d13528c110c71a70040424c32b4dff36da` | AI-adapted |
| `model/micro_tom/fit_mt.py` | Adapted by Claude from the Ailsa Craig fit code (header gives source) | first commit b7f1b3b | `2ca1e0f9ab7e7b13485ae9f5626e66c5bb0d6aeda8b02a55c5bc705c0d09082e` | AI-adapted |
| `model/micro_tom/identify_mt.py` | Written new by Claude (Phases 5-10) | first commit 1f7d928 | `e46d7995d5c172b06359661d0a1253b4fbb28065aea37bd674b109e49e5666d6` | AI-written |
| `model/micro_tom/sets_mt.py` | Written new by Claude (Phases 5-10) | first commit d8eb8c5 | `82a3d719283d851b6bbbfec1999e110714fbd10854f832a09799fd23caa66cb1` | AI-written |
| `scripts/micro_tom/C018a_pass1.py` | Written new by Claude (Phases 5-10) | first commit 1f7d928 | `e3da3d97d4faafdb5a4f0220c95bc3de432f082627a96fa79b99ff27633fb2a0` | AI-written |
| `scripts/micro_tom/C018a_pass2.py` | Written new by Claude (Phases 5-10) | first commit 25d1039 | `323a91b93efbe7acb5e2039355521ea3583dd5815c3be96738475ac77943a26f` | AI-written |
| `scripts/micro_tom/C020_pass1.py` | Written new by Claude (Phases 5-10) | first commit 6291cff | `599db47a054a1810d090e2ac8727248c1b26ce724de7074901ad01ccff832113` | AI-written |
| `scripts/micro_tom/C020_pass2.py` | Written new by Claude (Phases 5-10) | first commit 93d7600 | `5b7b1cc3b5ee7b13b6a8fad4abc9f4ae823b321502ab698d3f85e6bda4cce30a` | AI-written |
| `scripts/micro_tom/C035_pass1.py` | Written new by Claude (Phases 5-10) | first commit a46ed9c | `75ef49b666a91a9257c44e06ecb79ad76698dbc9375e3ff121a40f49d3933234` | AI-written |
| `scripts/micro_tom/C035_pass2.py` | Written new by Claude (Phases 5-10) | first commit 61aa5f1 | `1be143fef007112d8b8f0396dcb0d937d286cb84b07abd5a46b5dfb485cb67b1` | AI-written |
| `scripts/micro_tom/C064_pass1_common.py` | Written new by Claude (Phases 5-10) | first commit 64f37fe | `f8ce7b3e14248aa67d96237b5663858a9acf4933d6c4f6438298270101a11d60` | AI-written |
| `scripts/micro_tom/C064a_pass1.py` | Written new by Claude (Phases 5-10) | first commit 64f37fe | `522b7669c1123503d987542cdda301e9d8fa7d0c0815583cf5ae90628460a768` | AI-written |
| `scripts/micro_tom/C064a_pass2.py` | Written new by Claude (Phases 5-10) | first commit 9c78e0b | `e7f4e43261f5100866c5b79eb8c2e65f1ef1bd792f0e95e3828f27815c76b690` | AI-written |
| `scripts/micro_tom/C064b_pass1.py` | Written new by Claude (Phases 5-10) | first commit 64f37fe | `7f06bf0070521cfc588b6e7b763a4ea3c577cc7a20e9469c05b15c0e41bfe2ec` | AI-written |
| `scripts/micro_tom/C064b_pass2.py` | Written new by Claude (Phases 5-10) | first commit 573219b | `05b3351a4fe47467d997316e2515d759a4eb205e96952e50c181f844302f45e8` | AI-written |
| `scripts/micro_tom/C106a_pass1.py` | Written new by Claude (Phases 5-10) | first commit 405d974 | `9e55ebb82f555e9fa6f4a6d91f164b2541e91e33b058aa9012e3b83e67e4aded` | AI-written |
| `scripts/micro_tom/C106a_pass2.py` | Written new by Claude (Phases 5-10) | first commit 5dc9c98 | `116843a971461f859109bac76702b62aaa7cbea99b7e9dca1e54096a0c86726f` | AI-written |
| `scripts/micro_tom/C111_pass1.py` | Written new by Claude (Phases 5-10) | first commit 7319030 | `7ab4a029f0bf9eedc83260fd06a4d96d306d0bccc76f5238db06576e642c942f` | AI-written |
| `scripts/micro_tom/C111_pass2.py` | Written new by Claude (Phases 5-10) | first commit b7f1b3b | `e5f3b7ba67e068b15ed04ab2e65ef01331137698df9c414a026f219006ade2a6` | AI-written |
| `scripts/micro_tom/C114_pass1.py` | Written new by Claude (Phases 5-10) | first commit e461e91 | `d6ba2183fa0b5977f047ce6c8159679922c0ba0d1878edaf9ca824da3e929981` | AI-written |
| `scripts/micro_tom/C114_pass2.py` | Written new by Claude (Phases 5-10) | first commit e389d36 | `c99ce2ecd2b9564e0d7098a84b588c40d1dec64e275650744c435912528ee757` | AI-written |
| `scripts/micro_tom/C117_pass1.py` | Written new by Claude (Phases 5-10) | first commit 1f7d928 | `4ea428d1efe8b1db64956bfe7de9455c69062d60199300b8ccbad67eed22607c` | AI-written |
| `scripts/micro_tom/C117_pass2.py` | Written new by Claude (Phases 5-10) | first commit 25d1039 | `9c30260f26a16e17f2accd0a06dd11a33cb0c50f35d8032f66a8f6d7ac7179fc` | AI-written |
| `scripts/micro_tom/C138_pass1.py` | Written new by Claude (Phases 5-10) | first commit e461e91 | `b2096df8bc15773096d11a0228a44c9312cc5b9c0d316d8860860ef2236360af` | AI-written |
| `scripts/micro_tom/C138_pass2.py` | Written new by Claude (Phases 5-10) | first commit e389d36 | `c96d1c410cfa57b86a3d0c2aa75709e8fb5e15b4b04ebf7894f459254afa55fa` | AI-written |
| `scripts/micro_tom/build_integrated.py` | Written new by Claude (Phases 5-10) | first commit d8eb8c5 | `e88181086958d104e3a2d7edef251c63cc55b0e38ba763d977820416d77ffcf2` | AI-written |
| `scripts/micro_tom/compare_passes.py` | Written new by Claude (Phases 5-10) | first commit 0f15709 | `dcf3aa5e0ec192d65ba1175cc82b6efd6fa1f7b0dd1e0651a6ffbdf691b19789` | AI-written |
| `scripts/micro_tom/early_points_informed_mt.py` | Written new by Claude (Phases 5-10) | first commit 4d98168 | `6c77dd4c224e055fa40b422b239a7cefdc65f7e6605ca93cf1efc758d22161a2` | AI-written |
| `scripts/micro_tom/early_points_mt.py` | Written new by Claude (Phases 5-10) | first commit 1d5b955 | `7ddad1d929c02f97900d02bfe9868ab74870d283ade22ecdb1cf586773e687cb` | AI-written |
| `scripts/micro_tom/form_compare_mt.py` | Written new by Claude (Phases 5-10) | first commit b24afb0 | `522f07aacb723acf19d8478688513600689e0685b31ad7819137e42744c41854` | AI-written |
| `scripts/micro_tom/onset_intervals_mt.py` | Written new by Claude (Phases 5-10) | first commit a2f4f8c | `357c7e4d541d281003d952397d722ae0d23c325d56416bc0f7b5c6ced6006040` | AI-written |
| `scripts/micro_tom/onset_precision_mt.py` | Written new by Claude (Phases 5-10) | first commit d2bd986 | `0f0c187ce93544772ed572aa5639a15e7e00a4d55f4e634e8a4be9f4cff5cd3f` | AI-written |
| `scripts/micro_tom/oracle_f0_mt.py` | Written new by Claude (Phases 5-10) | first commit 305c4bd | `a54f9a3ad848177d382cd7790f67ec9dd79494ddb3fe2cc5325dab57baf91f78` | AI-written |
| `scripts/micro_tom/oracle_onset_mt.py` | Written new by Claude (Phases 5-10) | first commit ac2adad | `40919a8c236ea9ce366a38ad9e066a2992bc05bf9a26b15dc04990ae7b1d2edf` | AI-written |
| `scripts/micro_tom/oracle_rates_mt.py` | Written new by Claude (Phases 5-10) | first commit 4d98168 | `d2eea526509d711b92af3258b85d82df72eb4542f63bfcaa7cb2a019be320ab2` | AI-written |
| `scripts/micro_tom/param_table_mt.py` | Written new by Claude (Phases 5-10) | first commit 8c1ac65 | `d48c34b9dc45a53bc556bd520b1f03d01a0aedfedd6bb0b576b44cd549c3aa4e` | AI-written |
| `scripts/micro_tom/plot_cold_mt.py` | Written new by Claude (Phases 5-10) | first commit 5b60c8e | `684c02ef9fb4a9837b4a73daf5772d6c8e383c1d0e440649ca4ec0a156c9e687` | AI-written |
| `scripts/micro_tom/plot_fit_mt.py` | Written new by Claude (Phases 5-10) | first commit 631ca37 | `2fae415afbb34eb357545f82987ddec3b13f7a768e4d2d71567fa4b60bb41cc1` | AI-written |
| `scripts/micro_tom/plot_oracle_mt.py` | Written new by Claude (Phases 5-10) | first commit a4ace52 | `23803c1347bb94322e4d52747c322328dfa57829b25344a126567917f96d6ead` | AI-written |
| `scripts/micro_tom/run_dev_queue.sh` | Written new by Claude (Phases 5-10) | first commit 8d8d072 | `007368aa550e30b3e62f0974e2a8ab6ae4451980724d8b91bf810d1cbbd1009d` | AI-written |
| `scripts/micro_tom/summarise_dev_mt.py` | Written new by Claude (Phases 5-10) | first commit 535b5b6 | `c51d27cd2cf1aec60e5978c51cc41dd0c34fd925b499b7ced86a50df54e89d69` | AI-written |

### Student instructions since 2026-12-13 (verbatim where typed by the student)

- Student (2026-12-13): "brainstorm other things that can be done to help expand or glorify the abstracts that i would
  be making ..." (deep research on deficits; strongest honest framing; see `docs/micro-tom_model_it_end_goal.md`).
- Student (2026-12-13): "do the gloforitied version, but i would keep on working until finished before focusing on
  fine-tuning the abstract".
- Student (2026-12-13): "commit to github fully and reach a stopping point for now and leave a note ..." (stop at
  19:44 EST).
- Relayed by the coordinating session (2026-12-26), student's words there: "continue the existing workflow and don't
  stop until you've finished the furutre steps, do so for all the ethylene chats and projects". Conditions relayed
  with it: fits only on mains power, at most 3 worker processes, the repository is public (nothing from papers,
  nothing sealed, no personal details).
