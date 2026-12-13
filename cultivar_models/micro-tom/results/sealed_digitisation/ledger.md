# Sealed test digitisation ledger (hashes and counts only)

AI-written (Claude), 2026-12-13. Sealed subagents report only file paths, row counts, SHA-256 values, unit-conversion
type, design flags and hidden-point counts (`docs/micro-tom_sealed_digitisation_spec.md`). The main session has
never read the sealed folder. No values appear here.

| Series | Pass | File | Rows | SHA-256 | Units | Design flags | Hidden points | Date |
|---|---|---|---|---|---|---|---|---|
| C022 | A | passA.csv | 7 | fb13526859157e20790d832496e6118de804ca9ff390566f05d1ae46def349dc | uL kg-1 h-1, x1 | none (Methods 25 +- 1 C; 1 h chamber) | 4 of 7 overlapped (1 fully) | 2026-12-13 |
| C022 | A | passA.py | — | 4737254cfbfd71a1ff30978c3210ee1c63326e01bf72933a1bae2ba56e1ddff9 | | | | 2026-12-13 |
| C022 | A | design_notes.md | — | e677fbfe94020b899b1809c953ccb5887947c8497ec21918ce3d751e1586db4d | | | | 2026-12-13 |
| C022 | source | article.pdf | — | 585a3b1f0d2329c17d210342342e849904f85d9e4ec0693b6906cd04cc22f4d6 | | | | 2026-12-13 |
| C022 | source | Fig6_full.jpg | — | 54847b97b6badb7f9feacecb00640b437e675f6b4b1e9d194f37f0699f217342 | | | | 2026-12-13 |
| C017 | A | passA.csv | 8 (5 valued, 3 blank: fully hidden) | 05585741528f11510893bc82cd5e6498b969535570a2dfde46779e15662dc5d3 | uL kg-1 h-1, x1 | none | 3 of 8 fully hidden (left blank), 3 half covered | 2026-12-13 |
| C017 | A | passA.py | — | b122533df3bcec6877ec3c388755805b9d80431e9983af35b4318c63473055d7 | | | | 2026-12-13 |
| C017 | A | design_notes.md | — | 2f333b9fbd16ec952bda5def7555324606fe3e8368aebf6b375f92688b920992 | | | | 2026-12-13 |
| C017 | source | article.pdf | — | f79abcfc97266619a09d52b82ed0a80e7f6832d72ce2c22cd0c5f512965dc4b8 | | | | 2026-12-13 |
| C017 | source | fig4.webp | — | ab25d1cc84c9a73b4e9ae9a3d59d9b5944910876a8524509f15355216e51aba4 | | | | 2026-12-13 |
| C132a | A | passA.csv | 9 | 90fed0da9b53df85122312d79bc6549f53071ce70735ea06308aab1da420fb42 | uL kg-1 h-1, x1 | none | none (day-0 marker shared by three curves; 2 partly covered) | 2026-12-13 |
| C132b | A | passA.csv | 15 | cc84a1c18fe7ba290c999214aeef2eb4bd316058d7f37e7d96d1a4d51c8a711e | uL kg-1 h-1, x1 | none | none (shared day-0 marker; 2 partly covered; 1 error bar blank) | 2026-12-13 |
| C300 | A | passA.csv | 5 (0 blank) | e719643de19e12dd0bf77448dc02df516033733b3af2a4dcd4b630c616ecdf11 | uL kg-1 h-1 FW, x1 | none (detached MG, 20 C stated, 1 h jar; bar chart) | 0 | 2026-12-13 |
| C300 | A | passA.py | — | fa9ff8ffbd55ec698915efdf2aa6cfac4c57fe73db3a6966089278caaf7e33ca | | | | 2026-12-13 |
| C300 | source | article.pdf | — | 333af58ba5808132e588d1ebd8d45a939f30436dba5f02af80b4958133d135b6 | | | | 2026-12-13 |
| C300 | source | Fig2_full.png | — | 4ad67101b885a466599f73589085c5fdc3ed3777c02a6da74a6b460b05a5ee1f | | | | 2026-12-13 |
| C022 | B | passB.csv | 7 (0 blank; 2 fully hidden placed on the WT line at their x ticks, flagged) | ec91b4bbc233b219e54aaa772831e436ab51cd8ed3ef7224f570d3ad9e22474c | uL kg-1 h-1, x1 | none | 2 fully hidden, 2 partly covered | 2026-12-13 |
| C022 | B | passB.py | — | 616a7058f908cda46d3e43d04b69a5920753e8f2a0dac7c4c82e09c0c6e8621d | | | | 2026-12-13 |
| C022 | compare | final.csv | 7 | 82b2365fe8099b348617d312287cd30db52673f4e865ba57c20f4cc8a1553069 | | 7/7 matched, 0 disputed, median abs dz 0.0061, max 0.0457; label none | | 2026-12-13 |
| C017 | B | passB.csv | 8 (3 blank: fully hidden) | 30931510a712c69df509dcbf2e8348f499d11fe4054ef306cdc45a797cf08fdc | uL kg-1 h-1, x1 | none | 3 fully hidden (blank), 2 partly covered | 2026-12-13 |
| C017 | B | passB.py | — | 976f31362aeb36deca93d3d4bd5e758fd51cb74692ea49feb460e9e99edd3e25 | | | | 2026-12-13 |
| C017 | compare | final.csv | 5 | dbd1c95bed7c43c36e46ece7f6b2f095307e7145072d12c96aa7b9e77a1728ed | | 5/5 matched, 0 disputed, median abs dz 0.0027, max 0.0096; label none; same 3 days blank in both passes | | 2026-12-13 |
| C300 | B | passB.csv | 5 (0 blank) | 6811210fff4e4b2a20d9bf0e74219d9730277bc92fb1ea60294c5cb1f7381999 | uL kg-1 h-1 FW, x1 | none | 0 | 2026-12-13 |
| C300 | B | passB.py | — | b0edb040fcae6308b98c9f725c9690f76c850aa47339518018dcb1ece28e2c5a | | | | 2026-12-13 |
| C132a | B | passB.csv | 9 | c365504dc509c4bf1f34a4d8cd875ffc770b8d08228a76c410fe07231175ec79 | uL kg-1 h-1, x1 | none (incubation jar 30-60 min per assay, not sealed storage) | 0 hidden, 3 overlapped | 2026-12-13 |
| C132a | B | passB.py | — | fe0f75150fcfc7002456a2b5b00b4fcdc1aa6097ae0eb45642e72bb697109434 | | | | 2026-12-13 |
| C132b | B | passB.csv | 15 | 4716465d3f2aad5eb90f4bfdfded118a37a8b04d8f108bccf279f03a94af9b01 | uL kg-1 h-1, x1 | none | 0 hidden, 4 overlapped | 2026-12-13 |
| C132b | B | passB.py | — | 5a751101cf01394a071a7e5eb7133cf8dfac001968ff1a602c138126f26a1b60 | | | | 2026-12-13 |
| C300 | compare | final.csv | 5 | ecf76d7639683c492bedbf364d43f01bf09e0c8293fd7a5b573b63e22a9d8df5 | | 5/5 matched, 0 disputed, median abs dz 0.0033, max 0.0068; label none | | 2026-12-13 |
| C132a | compare | final.csv | 9 | e3a79963edb6ebf0f61bfc4f31bf9fd7e36786ec5c8f0697fc32aa516db1d4e0 | | 9/9 matched, 0 disputed, median abs dz 0.0049, max 0.0279; label none | | 2026-12-13 |
| C132b | compare | final.csv | 15 | 477c730490acf509f47d70e2909ffac1ac04813eae5605093f992180ef04ffff | | 15/15 matched, 0 disputed, median abs dz 0.0279, max 0.1049; label none | | 2026-12-13 |
| C153 | A | passA.csv | 15 (2 blank: fully hidden) | 7a17d05ead27453e2b742f974ad1304907613bccbce0c49cd47936a8d97081a3 | nL g-1 h-1, x1 (FW assumed, DW never mentioned) | already-known facts only: temperature unstated (grid rule); cultivar by the background rule; categorical time axis (days from tick labels); low-resolution figure | 2 fully hidden, 5 partly covered | 2026-12-13 |
| C153 | A | passA.py | — | 6a68280f8345646b83c4fbedcf79dace6545a24dbbb5e72d1a6fe501048acea8 | | | | 2026-12-13 |
| C153 | A | design_notes.md | — | e910f44e3b0c945b5c16cf31dd2aa5d8816503bac980492c2de53925e60f8506 | | | | 2026-12-13 |
| C153 | source | fig2_NPH-246-2392-g003.jpg | — | 752d4aa9adb03f3ca7ee76b67bfe225c564ebd1a10e812b202dac4bdca49d2f0 | | | | 2026-12-13 |
| C153 | source | pmc.xml | — | e6b510d6ffaaa4826839413fa5c6de7f03f0bd5dfd91d51f61423876b5534638 | | | | 2026-12-13 |
| C153 | B | passB.csv | 15 (2 blank: fully hidden) | c978cfc46410ad23601e90215bfe11b77a3c7e15c5232cce11d267852561d061 | nL g-1 h-1, x1 | none | 2 fully hidden | 2026-12-13 |
| C153 | B | passB.py | — | 6d3b8c84948c25abb21716a99d747e05ac2aa63ef6408f05e82444cc26bd93de | | | | 2026-12-13 |
| C153 | compare | final.csv | 13 | 2dfcc2fc7272f2a391b2bcf088244631b1c7015dbd11b31a5c9c3489c3a116be | | 13/13 matched (2 blank rows dropped), 0 disputed, median abs dz 0.0063, max 0.0762; label none | | 2026-12-13 |
| C301a | A | passA.csv | 4 (stage axis) | bb491ee6a8f93d1fa28ba0ab1f04d156e2671cbd941ff74299558a4b04215257 | pmol kg-1 s-1, x0.088092 (FW, axis label) | stage-axis class (secondary); X2 ambiguous; X1/X3/X4 not triggered | 1 fully hidden (placed at the covering marker, wider tolerance) | 2026-12-13 |
| C301a | A | passA.py | — | 7c4d01e8432f73161ea19399c355d9c0eadfe3965601ce15e9e79038e81bb66a | | | | 2026-12-13 |
| C301b | A | passA.csv | 4 (stage axis) | fd65adb21ff7946e9d9370a927a634cca35184d95177918528cdc3d91e2615ed | pmol kg-1 s-1, x0.088092 | as C301a, plus a breaker start | 1 half covered | 2026-12-13 |
| C301b | A | passA.py | — | 1094490faf3206256cf451eca4f54e229f9a39939fed6e15847412faa1f453ae | | | | 2026-12-13 |
| C301a | B | passB.csv | 4 (1 blank: fully hidden) | e463cd8bc69860d4dc0edc61115d832ed37acf17830279ad39c5e26c6ba95db2 | pmol kg-1 s-1, x0.088092 | none | 1 fully hidden | 2026-12-13 |
| C301a | B | passB.py | — | b973d3024372b2ce59d0213639bbc8e18a997199293b029fefab0331ea3e928e | | | | 2026-12-13 |
| C301b | B | passB.csv | 4 | ceda542d5b7e42e9930b8a9cef2188d0080c012ad32e436e132a84cf132c8e50 | pmol kg-1 s-1, x0.088092 | none | 1 partly covered | 2026-12-13 |
| C301b | B | passB.py | — | 0d47bf1a9696b02c9902415b6bfffe8bd52eb2e422ca3966aee4fbdfbb285787 | | | | 2026-12-13 |
| C301a | compare | final.csv | 3 | c8999798d3dbf7e09f4db290bebddebd0c52a4c19f61126936b4c1c5315c11d8 | | 3/3 matched on stage (1 pass A hidden row dropped by rule; pass B blank row skipped), 0 disputed, max abs dz 0.1667; label none | | 2026-12-13 |
| C301b | compare | final.csv | 4 | c4e2e17cf564094ceb736e9ee32a4e0ca617f5cee01ba36615c5c5aae95bcced | | 4/4 matched on stage, 0 disputed, max abs dz 0.0181; label none | | 2026-12-13 |

Notes:
- C017's three fully hidden markers are left blank by pass A (never invented). The point count for the 4-point rule is
  taken from the final file after pass B and the comparator.
- The C022 digitiser reported that the project's Write-tool hook blocked the sealed path, so it wrote with shell
  commands, after checking that `sealed/` is git-ignored.
- C132a/b pass A read the vector drawing of Fig 4A from the open-access PDF (PMC cloud copy, MD5 matched to the
  PMC manifest). The PMC website and Europe PMC returned bot-check pages, which were not bypassed.
- C300: the axis label prints "C2H2"; the digitiser reports that Methods and Results say C2H4 (a typo, not a design flag).
- 4-point check (protocol section 5): C022 final has 7 rows and C017 final has 5 rows, so both pass. C300 (5) and C132a (9) still need pass B and the comparator.
- 4-point check, test series so far: C017 5, C022 7, C132a 9, C300 5. All pass. C153 is pending.
- C153: all of its design flags were already known at the freeze (unstated temperature: grid rule; Micro-Tom by the background rule). The low-resolution figure gives the doubled digitisation floor (section 7). The categorical x axis was read from tick labels. No PDF was obtained (bot check not bypassed).
- All 6 primary test series are final, every pair agrees and none is dig-disagree. 4-point check: C153 has 13 points, so all pass. Secondary C301a/b (stage axis, descriptive) are pending.
- C301a/b: the digitiser applied the withdrawn units rule v1 and flagged them units-unresolved. Under rule v2 (deviations log, 12-13) a per-mass unit read from the axis label resolves them, unless a unit doubt is recorded. These series are secondary and descriptive only.
- Units rule v2, test (c), sealed yes/no check (2026-12-13; text columns only): every primary test series (C017, C022, C132a, C132b, C300, C153) has a per-mass rate unit and no recorded unit doubt. All are resolved, fresh weight, c = 0.1. In C300 the axis prints the gas as "C2H2" where the Methods say C2H4, but the rate unit (uL kg-1 h-1) agrees in both. Both passes call it a typo. This is a gas-name typo, not a unit conflict, so test (b) is not triggered.
- C301a: pass A placed the fully hidden stage-M control marker at the centre of the covering marker (flagged hidden = yes). Pass B left it blank. The spec says to leave fully hidden markers blank and never invent points, so the comparator drops pass A rows flagged hidden = yes (rule-based adapter, applied before comparison).
- C301a/b comparisons used `_std` copies, with the curve labels harmonised to "control" (text only) and the C301a pass A hidden row dropped. The hashes in agreement.json are for the `_std` files. Secondary and descriptive only.
