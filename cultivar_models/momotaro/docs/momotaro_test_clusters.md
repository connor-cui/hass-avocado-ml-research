# Momotaro arm: test clusters (post-no-go exploratory external check)

AI-written (Claude), 2026-12-08/10. Protocol draft revision 3, section 10. Whole clusters; assigned by the split
rule (everything outside the development cluster that qualifies by metadata and is not partly exposed). Metadata
only: no value of these series has been digitised or viewed by the main session. A metadata subagent viewed the
figures on 2026-12-08 to count points and reported counts only.

| Cluster | Series ID | Paper | Figure | Temperature | Start | Points (metadata) | Role |
|---|---|---|---|---|---|---|---|
| GIF | GIF06-F2-CTRL | Nguyen, Nakano, Maezawa et al. 2006, J-STAGE (record A2-005 / B2-C08) | Fig. 2, untreated control | 20 C | turning (breaker rule) | 12 (low confidence) | scored once, descriptive |
| MIE | MIE01-F5B-NA25 | Win Win Myint, Motonaga et al. 2001, Part 1 (record A2-003) | Fig. 5(b), normal atmosphere | 25 C | mature green (未熟) | 14 | excluded (X3), digitised sealed, shown only |

Not scored: KOR (partly exposed), the Dotaerang sensitivity series (B1-01, A1-002), HOK (no plotted series).
The loader must refuse GIF06-F2-CTRL and MIE01-F5B-NA25 unless the scoring lock exists.

History: revision 2 (12-10) listed MIE as a test cluster; the blind series-list check applied X3 to its storage
design and the author agreed on the design fact (closed desiccator, ventilated every 24 h).
