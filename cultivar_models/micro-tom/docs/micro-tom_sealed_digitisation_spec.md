# Sealed digitisation spec for test and secondary series (Phase 4; brief Phase 4; protocol v1.0)

AI-written (Claude), 2026-12-13. **Only sealed subagents follow this spec.** The main session never reads the sealed
folder and receives only the numbers in "Report".

**Sealed folder:** `D:\Connor's_Drive\Codex_Editing\sealed\micro-tom\` (outside the repository, git-ignored). Each
series gets its own subfolder `<SERIES>\`.

| Series | DOI | Figure (inventory) | Curve |
|---|---|---|---|
| C017 | 10.3389/fpls.2015.01073 | Fig 4 (panels E-G) | WT/control fruit ethylene production, 25 C |
| C022 | 10.1038/srep39155 | tomato ethylene panels (e-g) | WT/control, 25 C (Methods 25 +- 1 C governs over the legend) |
| C132a | 10.1093/hr/uhae095 | ethylene figure | WT, constant 20 C arm |
| C132b | same | same figure | WT, 12.5 C arm (secondary) |
| C153 | 10.1111/nph.70127 | ethylene figure | WT control (vs E8::ATG4-RNAi); temperature unstated |
| C300 | 10.1007/s13580-025-00740-9 | Fig 2 | air control (21 % O2), 20 C |
| C301a / C301b | 10.1016/j.postharvbio.2019.03.006 | Fig 1 | MG-harvest and breaker-harvest controls (stage axes; secondary). The PDF is at `D:\Connor's_Drive\Codex_Editing_downloads\micro-tom\MT_C301_Suzuki_Nagata_2019.pdf`; copy it into the sealed subfolder |

**Rules**
- **Downloads:** open-access article PDFs or figure images only, from the publisher or PMC / Europe PMC, saved
  straight into the sealed subfolder. No CAPTCHA bypass, no logins.
- **Digitising and units:** as `data/experimental/micro_tom/DIGITISATION_SPEC.md` (axis calibration, masks or
  manual picking, overlays, units to uL kg-1 h-1, time to days, never invent points). Every file goes in the sealed
  subfolder, including the scripts:
  - pass A: `passA.csv`, `passA_overlay.png`, `passA.py`;
  - pass B: `passB.*`, done by a different agent that never opens pass A;
  - comparator: `compare.py`, `final.csv`, `agreement.json`, applying
    `cultivar_models/micro-tom/docs/micro-tom_digitisation_agreement_rule.md`;
  - pass C (only if disputed points): `passC.*`.
- **Design facts:** each digitiser also writes `design_notes.md` in the sealed subfolder (temperature, stage,
  control, enclosure, units, n). It stays sealed. If a design fact may break a protocol rule (for example the rate
  is internal concentration, or the fruit were sealed throughout), report only "design flag: <rule>", never values.
- **Never** put a value, a time course shape, a peak day or any outcome in a reply, a file outside the sealed
  folder, or a commit.

**Report (the only thing that leaves the sealed folder)**
- Digitisers: the file paths; the row count; the SHA-256 of each file; the units-conversion type (for example
  "nL g-1 h-1 -> x1" or "dry weight: own basis"); design flags; and whether any point was hidden.
- Comparator: the counts and statistics listed in rule 6 of the agreement rule, the SHA-256 of `final.csv`, and the
  label (`dig-disagree` or not).
