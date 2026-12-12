# Independent audit A: storage-term (E-AGE) blind test

Auditor A (AI, Claude), 12 Dec 2026. No existing file was modified. Everything was re-run in a copy
(`D:/hass_audit_tmp/A/`, built with `git archive main`). The audit scripts are there too: `loso_check.py`,
`sens.py` and `tsens.py`.

## Findings

### Order, blinding and hashes

1. **OK: commit and push order.** The commits are on `main`. They are not on the checked-out branch
   `ailsa-craig-tomato`, where the folder is untracked. The local `origin/main` reflog records these push times:
   d9815bf (sealed draw, 11 Dec 15:55), d03f791 (protocol, scorer, frozen predictions, kappa, fitall and hashes,
   pushed 14:11:16), 898f95d (extraction task and deviations, 14:12:19), c3249ff (readers A and B, 18:16:23),
   8e9f980 (adjudicated CSV, 18:16:57), b235a35 (score, README and post hoc, 18:18:16). The readers' scratch files
   in `D:/hass_research_tmp/extract_A|B` are dated 14:13 onwards, after the preregistration push. The hashes were
   taken at 19:11:08 UTC and the frozen predictions at 19:08:30 UTC, both before the commit at 19:11:10 UTC.
   Limitation: the timestamps and the "unopened" claims come from the same AI system. Only the git push order can
   be checked from outside.
2. **OK: hashes.** All 10 SHA-256 values in `protocol_storage_term_hashes.json` match the working-tree files byte
   for byte. The `.py` files and the protocol have LF endings. The four JSON outputs have CRLF endings, written by
   Python on Windows. With CR removed, every working-tree file in the folder is identical to its blob on `main`.
   The committed (LF-normalised) blobs of the four JSON outputs therefore differ from the hashes only by line
   endings, which is the expected `core.autocrlf=true` effect. A reproducer who checks out on Linux will get hash
   mismatches for those four files. This is worth one sentence in the README.
3. **OK: the sealed groups scored are the drawn groups.** Re-running the draw (`numpy 2.2.6`,
   `default_rng(20261211)`, same pool) gives the permutation head Dixon2008, RodriguezAlarcon2021, VazquezLopez2022,
   matching `sealed.json`. None of the three appears in `merged/ripening_times_analysis.csv` or
   `firmness_curves_analysis.csv`. Before d03f791, the only repository mentions are design-level: screening notes
   (title plus about 800 characters of Methods), the reader "never open" list, and STATUS. One small exposure
   point: `Dixon2008_lowtemplimits/text.txt` already existed on 11 Dec 15:22, before the sealing. I found no
   evidence that anyone read it, but its existence should be disclosed.

### Development honesty

4. **OK: development used scored database sources only.** `dev_residuals.py`, `fit_kappa.py` and `fit_fitall.py`
   read only the database analysis table (13 S-block sources: Arpaia1993, CamposGutierrez2020, Chaplin1984,
   Chirinos2022, Donadon2009, Fuentealba2016, Lemmer2005, Lemmer2010, MenaChacon2025, Quezada2005, Villanueva1990,
   Vuthapanich1995, Woolf2003). No sealed group is among them. Small database-level oddity, not part of this test:
   `sealed.json` excludes CamposGutierrez2020 because its "full text [was] never obtained", yet it has 9 rows in
   the analysis table and is a development source here.
5. **OK: KAPPA = 0.35 reproduces exactly.** In the copy, `dev_residuals.py` gives identical JSON (136 rows), and
   the band source-means come out as −0.601, −0.168 and +0.505. `fit_kappa.py` gives 0.35 with train loss
   0.2413466549658888, identical to `kappa.json`. `fit_fitall.py` gives coefficients identical to `fitall.json`.
6. **MINOR: the development LOSO numbers cannot be reproduced from committed code.** The protocol and README quote
   several numbers that no committed script produces: LOSO E-AGE 0.250, M0 0.373, FIT-LOSO 0.248, BLIND 0.407,
   "terms on top" 0.30-0.35, the KAPPA LOSO range 0.35-0.40, and Q10 1.5-2.5 giving 0.245-0.250. My independent
   LOSO re-implementation is reported in finding 6a. The alternative forms tried (linear, log-duration, threshold
   Tc 4-8 C, equivalent age, band-pass rejected) were also selected on the same development LOSO. That makes the
   0.250 optimistic. The blind test is the remedy, but the README should say how many forms were tried and commit
   the scripts.
6a. **LOSO re-check:** see the "LOSO re-check" line at the end of this file.

### Scorer

7. **OK: `score_sealed.py` reproduces exactly.** A re-run in the copy gives JSON identical to
   `results/score_sealed.json` (extracted CSV SHA-256 0a2b1a0e...). Checks against the protocol: block keys match
   the text (S: source/lot/family/ripening T with at least 2 storage conditions; T: source/lot/family/storage/RH x
   drop with at least 2 ripening temperatures). The 0.5 d floor and block-centred mean absolute log error are
   implemented. The matched-cell rule drops rows where any competitor is None (9 T rows at 4 C; 0 S rows). The
   bootstrap is a percentile bootstrap over blocks, 10,000 resamples, seed 20261212. Exclusions: 4 MAP rows ("not
   air"), 1 censored row, 0 "condition not frozen". I checked the E-AGE arithmetic by hand (1 C/14 d: 8.34 x
   (1 − 1.313/8.04) = 6.978). One protocol rule is applied by hand in the README rather than in code: "a T verdict
   is quoted only with >= 3 blocks and a non-zero-width interval". It is satisfied.
8. **MINOR: a 5-block percentile bootstrap is anti-conservative.** With n = 5 the percentile interval is too
   narrow (variance factor (n−1)/n, coarse resampling). P2 has per-block differences
   [−0.076, −0.025, −0.043, +0.024, −0.142]. Its bootstrap upper bound is −0.006, but a t-interval is
   [−0.129, +0.024] (p = 0.13), and a sign test (4/5) gives p = 0.375. The preregistered rule was followed, so the
   verdict label stands. The README should still say that P2 "BEATS" sits at the edge of the method's resolution.

### Extraction

9. **OK: Dixon 2008, all 44 rows checked against the PDF.** I used `pdftotext -table`, page 3, Table 1. The column
   averages printed in the paper (6.7, 7.5, 6.6, 7.3, 5.2, 4.8, 4.2, 4.2) reproduce from the extracted cells,
   which confirms the column alignment. Methods: fruit were stored "before removal to 19.5 ± 1 C ... for
   ripening", and controls were ripened "immediately after harvest". Reading "Ripening time (days)" as days after
   transfer is therefore the natural reading. The paper never states it explicitly, and both readers noted this.
   The single non-stored control per lot is correctly shared by the 14 d and 28 d rows.
10. **OK: Vazquez-Lopez 2022 interpolation arithmetic.** I re-derived it from the digitised firmness sequences in
    the reader notes. Never-stored: 2(96.53−15)/(96.53−5.31) = 1.79. REF 8 d: 2 + 2(16.32−15)/(16.32−6.25) = 2.26.
    REF 16 d: 1.92. REF 24 d: 0.09. All correct. The ripening T of 21 C is confirmed in Methods (PSR at 21 C) and
    the REF-8 arm is normal air. A large caveat follows in finding 12.
11. **SERIOUS: the coding of the Vazquez REF 32 d row decides P1, and the protocol and extraction task disagree on
    it.** The hashed protocol's Vazquez rule says only "not reached = censored". The extraction task, written
    after the hash in 898f95d, adds "or if fruit were already at the endpoint at removal (value 0)". Neither
    deviation entry mentions this. REF 32 d was ripe at removal (8.2 N), so it was coded censored and dropped. It
    has not "not reached" the endpoint, so under the hashed protocol's wording it should be scored as 0 d (0.5 d
    after the floor). It is also inconsistent to keep REF 24 d (0.09 d, which floors to the same 0.5 d) while
    dropping REF 32 d. Re-scoring with REF 32 d included as 0 d gives:
    P1 E-AGE vs M0 −0.051 [−0.093, −0.012] BEATS, and P2 −0.081 [−0.185, −0.006] BEATS. So
    **fix_supported would be TRUE.** The committed coding was fixed before extraction and went against the
    candidate, so there is no sign of bias. But the verdict hangs on one figure-digitised row, and the README
    presents it as clean. This must be disclosed. I do not recommend changing the verdict after the fact.
12. **SERIOUS: P2 depends on a single within-interval interpolation.** The Vazquez block is 1 of 5 blocks but
    carries most of P2 (per-source difference −0.142 against −0.030 for Dixon). Its observations (1.79, 2.26,
    1.92, 0.09 d) all lie inside the first one or two 2-day sampling intervals. Reader B notes that "any time
    between 0 and 2 d fits the data" for the control. Setting the never-stored control to 1.0 d or 0.5 d, both
    equally consistent with the data, turns P2 into NO DIFFERENCE (−0.028 [−0.055, +0.001]). Treating REF 24 d
    (15.35 N, against the 15 N threshold) as ripe at removal also gives NO DIFFERENCE (−0.005 [−0.052, +0.053]).
    On Dixon alone: P1 BEATS (−0.033 [−0.070, −0.003]) and P2 NO DIFFERENCE (−0.030 [−0.063, +0.007]). In short,
    both primary verdicts flip under defensible single-row choices. "Beat a no-storage-effect baseline in a
    preregistered blind test" is not robust enough for an abstract headline.
13. **OK/MINOR: the Rodriguez Alarcon endpoint is fair and robust, but a weak measure of ripening.** Both readers
    used the thesis's own stated limit (external colour card value 3, sec. 7.4), taken as the first sampling day
    on which the 2-fruit mean reached at least 3. That is a defensible reading of the protocol. The data are noisy
    ordinal scores: several 4 C runs reach 3 at day 10 and fall back, and in 2 of 9 blocks the 22 C run outlasted
    the 10 C run. The chosen values also conflict with the thesis's narrative ("4 and 10 C ... about 26 d"). I
    re-scored the T test under reader A's alternatives ("stays at least 3" and "last observed day"). M0 still
    LOSES to Q10-2 (+0.127 [0.054, 0.163] and +0.149 [0.122, 0.163]) and to FIT-ALL, and M0 vs BLIND stays NO
    DIFFERENCE. So the T verdicts do not depend on the endpoint choice. Note that under "last observed day" many
    10 C values equal 26 d, the end of observation, and would need to be coded censored.
14. **OK: reader agreement.** A and B agree on 80/80 rows, all identical to the printed precision. Both took Vazquez
    values from the PDF vector coordinates, and the readings agree with the paper's stated percentages, so
    digitisation error is small. Agreement does not validate the shared judgement calls (15 N threshold, colour
    3 first-crossing, ripe-at-removal = censored), because both readers received the same task text.
    `adjudicate_sealed.py` was written after extraction and is not hashed. With 0 disagreements it has no effect.

### README claims

15. **OK: numbers in the README.** Every number in both result tables and the T paragraph matches
    `results/score_sealed.json`. Dev residuals (−0.60/−0.17/+0.51; 3/12/4 sources) match `dev_residuals.json`.
    Post hoc values match a re-run of `posthoc/dixon_vs_control.py` (identical JSON): 40/40, 24 (all 1-3 C cells x
    4 lots), and 0.143/0.463/0.451. The lot means 8.97 (8.975), about 6.05 and about 5.58 are correct. The 8 C
    band (E-AGE 0.486, M0 0.443, FIT-ALL 0.385, n = 3) supports "favour M0 and FIT-ALL".
16. **SERIOUS (wording): "all 40 stored lots".** The README's "Allowed, labelled post hoc" abstract sentence, and
    the b235a35 commit message, say "40 stored lots". There are 4 lots. The 40 are lot x storage-condition means,
    and each lot's 10 rows are compared with the same single control value. They are not 40 independent
    comparisons. Use "all 40 storage conditions (10 per lot, 4 lots from one study) ripened faster than their
    lot's unstored control".
17. **MINOR: the README treats a secondary result as a finding.** The protocol lists E-AGE vs FIT-ALL as "expected
    close; reported, no claim". The README verdict paragraph says the candidate "beat ... the empirical fit". Keep
    it in the table but drop it from the verdict sentence.
18. **MINOR: a preregistered risk is not reported.** The deviation log warned that "E-AGE may over-predict the 28 d
    vs 14 d shortening on Dixon 2008". It did. The mean log(28 d/14 d) is −0.103 observed, −0.266 for E-AGE and
    +0.019 for M0 (20 pairs). The README should report this outcome. It is also why E-AGE and M0 tie on P1.
19. **OK/MINOR: the post hoc section is labelled and fair.** It states that the metric was chosen after the score,
    covers one source and does not change the verdict. Two additions are needed. (a) Each lot's control is a single
    value shared by all 10 ratios, so the comparison has 4 independent units. (b) On the post hoc metric M0 is
    slightly worse than BLIND (0.463 vs 0.451). The claim that centring "largely hides" the storage effect is
    roughly right: in an 11-row block the control-vs-stored contrast carries about 1/6 of the weight. Putting a
    post hoc result in an abstract right after a failed preregistered test invites a "rescue" reading. If it is
    used, it should be clearly marked as descriptive.
20. **OK/MINOR: the T-test caveat.** It says one thesis, probably shared batches, a colour-based limit and 4 C
    dropped, which is adequate. Add: the endpoint is a 2-fruit ordinal colour score that does not behave like
    ripening (4 C lots often reach it as early as 10 C lots, and 22 C outlasts 10 C in 2/9 blocks). The thesis's
    4 harvest batches (6/6/6/9 runs, identifiable from day-0 CO2) mean the 9 blocks are at most about 4 independent
    units. The verdict should be read as "M0's 10-vs-22 C ratio is steeper than this colour endpoint shows".

### Other referee concerns

21. **MINOR: weighting by block.** The test averages over blocks, so Dixon (one source, 4 lots) carries 4/5 of the
    weight and Vazquez's single 4-row block carries 1/5. The protocol says verdicts generalise only to these
    sources' conditions. The README should repeat that next to the verdict.
22. **MINOR: reproducibility package.** Add the audit's sensitivity table (findings 11-13) and the LOSO script to
    the folder, and note the CRLF hashing convention.

## Required corrections

1. README: add a "Sensitivity of the preregistered verdict" paragraph, keeping the verdict as preregistered:
   (a) REF 32 d ripe-at-removal coding conflict (protocol "not reached = censored" vs extraction task) and that
   including it as 0 d gives P1 BEATS and fix_supported = true;
   (b) P2 rests mainly on the 4-row Vazquez block, whose values lie inside one 2-day sampling interval, and
   becomes NO DIFFERENCE with the control at 1 d or REF 24 d treated as ripe at removal;
   (c) Dixon alone gives P1 BEATS and P2 NO DIFFERENCE;
   (d) 5-block percentile bootstrap: t-interval for P2 [−0.129, +0.024].
   State plainly that both primary verdicts are knife-edge.
2. Log the extraction-task censoring definition as a deviation (added after the hash, before extraction) in
   `deviations_storage_term.json`, as a new entry. Do not edit the old entries.
3. Replace "40 stored lots" with "40 storage conditions (4 lots)" in the README. Note the shared-control
   dependence and that M0 ≈ BLIND on the post hoc metric.
4. Remove "beat the empirical fit" from the verdict sentence. It is secondary and "no claim" by protocol.
5. Report the outcome of the preregistered stated risk (28 d vs 14 d shortening over-predicted about 2.6-fold).
6. Abstract wording: drop or heavily qualify "beat a no-storage-effect baseline in a preregistered blind test".
   A safer line: "A one-parameter storage term, preregistered and tested on sealed data, did not pass its blind
   test; its advantage over a no-storage baseline was small and sensitive to how one study's figure data were
   coded."
7. Commit the development LOSO / alternative-form scripts that produced 0.250 / 0.373 / 0.248 / 0.407 and the
   KAPPA LOSO range, or mark those numbers as unreproduced.
8. Expand the T caveat (non-ripening ordinal endpoint, about 4 harvest batches) and add one line on the CRLF/LF
   hash convention.

## LOSO re-check

Script: `D:/hass_audit_tmp/A/loso_check.py`. It refits KAPPA on 12 development sources, scores the left-out
source, and averages over sources, using the same loss as `fit_kappa.py` and 38 blocks / 136 rows.

- **Reproduced exactly:** M0 0.373 and BLIND 0.407.
- **Q10 = 2:** E-AGE LOSO 0.255, against the claimed 0.250. The held-out KAPPA range is 0.35-0.39, against the
  claimed 0.35-0.40.
- **Q10 = 1.5 and 2.5:** E-AGE LOSO 0.256 and 0.255, against the claimed 0.245-0.250.

The conclusions hold: E-AGE is far better than M0 in development, and Q10 cannot be identified from these data.
The exact figures are off by about 0.005, so the README/protocol number "0.250" should either be reproduced by a
committed script or changed to about 0.255. FIT-LOSO 0.248 was not re-checked. If 0.255 is right, FIT-LOSO was
slightly better than E-AGE in development.
