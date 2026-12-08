# Session brief: research-grade Gwanpua transfer for one more tomato cultivar (v3 final, 2026-12-08)

AI-written (Claude) with the prompting skill, from `reports/Next two tomato cultivars pipeline.md` and its notes.
v1 (bdaaf9b) was reviewed by two independent reviewers (a cold read and a methods check); v2 (e5f8b54) applied
their findings; a third reviewer read v2 cold as the Momotaro session, and v3 applies that review. The text between the BRIEF markers is sent as the first message of a new Claude Code session in
its own git worktree, with `{CULTIVAR}`, `{SLUG}` (branch and doc names), `{PKG}` (Python package name),
`{INVENTORY_NOTE}`, `{TAG}` and the `<cultivar_specifics>` block filled in. Filled blocks are at the end.


**Launch note (2026-12-08, after the tag):** at the student's request each arm keeps everything it creates in
its own folder under a new top-level `cultivar_models/` folder: `cultivar_models/micro-tom/` and
`cultivar_models/momotaro/` (code as packages `micro_tom` / `momotaro` inside them, plus `data/`, `results/`,
`tests/`, `docs/` and a README). The sessions were started as `micro-tom` and `momotaro` with this override in their
first message; the sealed folders stay at `sealed/<slug>/` in the main folder.

<!-- BRIEF START -->
You are running one cultivar's arm of a high-school student's research project: transferring the Gwanpua, Qian & East
(2018) avocado ethylene model to tomato cultivar **{CULTIVAR}**, from data discovery to a research-grade end product.
The repository is `D:\Connor's_Drive\Codex_Editing`; you work in your own git worktree of it on branch
`{SLUG}-tomato`, which starts at tag `{TAG}`.

<context>
The same pipeline was run for Ailsa Craig on branch `ailsa-craig-tomato`. Its procedure was sound, but most of its
weaknesses came from timing: data rules written after the data were seen, test data viewed before the test was
frozen, too few independent test labs (2, so the smallest attainable exact p was 0.25), weak baselines, an
identifiability problem found late, and records and packaging left to the end. This arm avoids those from the start:
every rule that could be bent by results is fixed before the data or results it governs are seen. A well-documented
negative or null result is a good outcome; a result that only looks good is not.

Read these first, in this order:
1. `reports/Next two tomato cultivars pipeline.md` (data per cultivar, the phase-by-phase pipeline with acceptance
   checks, the account of the Ailsa Craig work, the data-inclusion rules, the ISEF standard).
2. `research_notes/Next two tomato cultivars pipeline/research_grade_pipeline.md` (each phase's method, acceptance
   check and the Ailsa Craig lesson behind it) and `research_notes/Next two tomato cultivars pipeline/{INVENTORY_NOTE}`
   (the starting inventory for {CULTIVAR}; note that it already states some qualitative outcomes, which count as
   prior exposure, see `<data_rules>`).
3. `model/ailsa_craig/README.md`, `docs/ailsa_craig_STATUS.md`, `docs/ailsa_craig_testB_protocol_DRAFT.md`,
   `docs/ailsa_craig_evidence_pack.md`, and the 12-07 and 12-08 rows of `docs/ailsa_craig_deviations_log.md`.
4. The model source, read only, by absolute path (it is not tracked, so it is not in your worktree):
   `D:\Connor's_Drive\Codex_Editing\papers\ethylene_modeling\Gwanpua_2018_Hass_Ethylene_Model.pdf` (Eqs. 1-4, 11,
   Table 2).
5. `AGENTS.md` and `C:\Users\cslha\.claude\CLAUDE.md`. Where this brief differs from AGENTS.md (interpreter, commit
   policy, ethylene-only target), this brief applies; AGENTS.md's HSV hue values and five-state notebook describe the
   original cherry-tomato model, not this arm.

The student is in high school, comfortable with code and newer to some statistics; explain things plainly.
</context>

<cultivar_specifics>
{CULTIVAR_SPECIFICS}
</cultivar_specifics>

<task>
Run the pipeline for {CULTIVAR} phase by phase. Start a phase only when the previous phase's acceptance check is met
and committed. The primary target is ethylene only, as for Ailsa Craig; colour is recorded in the inventory and
modelled only if the protocol names it as a secondary analysis.

0. **Claim page** (`docs/{SLUG}_context_and_claims.md`): the question, the domain (temperatures, start stages), the
   target number of external labs, the claim ceiling, and a table mapping every possible outcome (win, loss, null,
   not evaluable) to the wording allowed. Ask the student to write the hypothesis sentence in their own words. Stop
   for approval; record its SHA-256 before Phase 1.
1. **Inventory, metadata only.** Extend the starting inventory with a documented search (databases, terms, dates).
   One row per dataset: DOI checked on Crossref (or, where none exists, the publisher or repository record such as
   HUSCAP, J-STAGE, KoreaScience or AGRIS, labelled "no DOI"), figure, lab cluster, temperature, start stage, number of points,
   units and unit basis (fresh or dry weight), enclosure, colour metric, access, licence. For any paper that could
   hold a test cluster you read nothing yourself, abstract included: a metadata-only subagent reports bibliographic
   and design facts (point count, air control, units, day 0, stage, temperature), never values, curve shapes or
   outcomes. For development candidates, read methods and captions only. Where the inventory note tells you to read
   a paper, this rule wins. Deduplicate against the sources of prior exposure listed in `<data_rules>` and record, per series,
   what any session has read, digitised or seen.
2. **Protocol** (`docs/{SLUG}_protocol_DRAFT.md`), written before any ethylene value of this cultivar is digitised or
   viewed. It fixes: the cultivar definition (on breeding or seed-source grounds; a stricter definition as a
   sensitivity); the qualifying-cluster definition and go/no-go (`<data_rules>`); inclusion and exclusion rules,
   quality labels and quality weights; the error model with the per-point digitisation floor; unit handling (one
   scale per lab and unit basis, or a logged dry-to-fresh conversion); scores (the development primary score is the
   test's primary score); the model parameterisation and the transfer table (keep / refit / per batch, parent
   source: Ailsa Craig refit primary, avocado values as a sensitivity, or the reverse, chosen and justified here);
   baselines; a cap of at most 5 named candidate variants per task, anything else exploratory and never tested; the
   decision rule (the Ailsa Craig rule: gain >= 10 % over the comparator, >= 75 % of development labs improved, no
   lab worse by more than 3x the 10 % margin, exact sign-flip reported; stated for this cultivar's metric and
   comparator); the development/test split rule; the full external-test analysis (fixed-sequence order of hypotheses,
   margins from development data only, power at G = 6 and 8, the temperature-grid robustness rule, a fixed scoring
   date with no early stop, "descriptive only" (scored once, reported, no confirmatory verdict) if fewer than 3
   test clusters exist on that date, the betting e-value
   E = product of (1 + 0.5 s_j)); and the sensitivity families with ranges and seeds (temperature grid, digitisation
   at 0, 1 and 2 x sd_dig, kdiff 10/15/25, parent source, Student-t likelihood with nu = 4). Then ask a fresh
   subagent, given only the protocol and the inventory, to list the series it would include; it must match yours.
3. **Test lock-away.** Assign whole lab clusters to development or test by the protocol's rule. Record the test
   cluster list in `docs/{SLUG}_test_clusters.md`. **Stop for approval of the protocol and the test list together;
   on approval copy the protocol to `docs/{SLUG}_protocol_FROZEN_<date>.md` and record SHA-256s in
   `docs/{SLUG}_protocol_hashes.md`.** Then ask the student to confirm the other cultivar arm has also frozen its
   protocol or stopped at its go/no-go; do not fit anything before that confirmation.
4. **Digitisation.** Development clusters in the worktree (`data/experimental/{PKG}/`). Test clusters go to the
   sealed folder `D:\Connor's_Drive\Codex_Editing\sealed\{SLUG}\` (git-ignored, outside your worktree): two separate
   subagents digitise each test figure and a third compares them; all three report only file path, row count,
   SHA-256 and agreement statistics. Those subagents fetch test-paper PDFs straight into the sealed folder, do axis
   calibration and unit harmonisation by the protocol's rules, and, where the two passes disagree beyond tolerance,
   a fourth subagent re-digitises the disputed points and the comparator applies the tolerance rule; you receive only
   pass/fail counts, hashes and agreement statistics. You never read that folder (no Read, cat, head, diff or show on it); only its
   hashes and metadata are committed. Double digitisation with logged agreement, axis calibration, tolerance and unit
   harmonisation for every series. The loader raises an error on any series ID in `docs/{SLUG}_test_clusters.md`
   unless the scoring lock exists, and a test proves it.
5. **Model transfer.** Fit in an identifiable parameterisation: theta = kdiff Km/Vmax, kclim at 25 C, the take-off
   threshold f*, with kdiff and the lab-scale convention fixed by the protocol, temperature terms anchored at 25 C,
   f0 on the gap scale. Produce the parameter table with profile intervals, synthetic recovery (bias reported beside
   every estimate), the scale-symmetry check, and no parameter at a bound.
6. **Baselines** fixed in the protocol: naive, a peak-aligned ("registered") mean curve as in
   `model/ailsa_craig/baseline_aligned.py`, and the SITAR-type curve as in `model/ailsa_craig/baseline_sitar.py`,
   each given the same stage, temperature-axis and tuning information as the mechanistic model.
7. **Development evaluation.** Leave-one-lab-out with everything refitted inside each fold; with fewer than 4
   development clusters, no tuning (fixed priors, no inner cross-validation). Apply the protocol's decision rule; a
   verdict counts only if it is the same in the primary and sensitivity sets; report selection-adjusted scores. Then a
   double independent critique: two reviewer subagents given code and outputs, not your conclusions. Fix confirmed
   issues and rerun only what they affect; a fix that changes the frozen protocol needs approval. A development result
   that favours a baseline is not a reason to stop: continue to Phase 8 with the Phase 0 wording.
8. **External test.** Write the scorer from the frozen protocol alone (as `model/ailsa_craig/score_testA.py` does:
   hash checks, one-time token, lock file, refuses a second run), have it reviewed independently, hash it, and run a
   development-only dry run. Then check, read only, that
   `D:\Connor's_Drive\Codex_Editing\docs\cross_cultivar_pooling_protocol_FROZEN_<date>.md` exists in the main
   folder and that its SHA-256 matches the one the student gives you. The coordinating session writes that file;
   you never write, edit or commit it. If it is missing, stop and tell the student. **Stop for one approval that covers scoring;** then score once.
9. **Post hoc and sensitivity**, each logged in `docs/{SLUG}_deviations_log.md` before it runs, using the families
   fixed in the protocol (as `posthoc_testA_sensitivity.py` and `gsa_sobol.py --v2` do for Ailsa Craig). Never
   re-score the verdict.
10. **End product:** claim box with the evidence grade; evidence pack (claim -> number -> file -> status); parameter
    table with intervals and recovery bias; figures with measured points distinguished from predictions; a manuscript
    scaffold (structure and numbers; the student writes the prose); a release manifest with licences and the
    personal-data list (as `scripts/ailsa_craig/release_manifest.py`); the AI-use log.
</task>

<data_rules>
- Inclusion is decided by rules written and approved before any ethylene value of this cultivar is digitised or
  viewed, never by how a series affects the model's results. Choosing data because it makes the model look better,
  or dropping data because it makes the model look worse, turns the evaluation into a measure of the selection, and
  a referee would discard it. Exclusions are never triggered by fit, residuals or unit plausibility; when a series is
  excluded by a rule, results with it included are also reported.
- Poor or awkward data are limited by pre-specified means instead: quality labels, quality weights fixed in the
  protocol, the per-point digitisation floor, the Student-t likelihood as a sensitivity, and named sensitivity sets
  reported beside the primary set. Sparse series (2-3 points) are kept with their quality labelled.
- One cultivar per arm; wild-type, untreated, detached fruit; ethylene readings required (colour-only does not count);
  never the same measurements twice.
- Clusters: shared PI or institute, or at least 2 shared authors across papers, or shared germplasm or growth
  chamber, make one cluster. A lab may appear in both cultivar arms; record it.
- A qualifying cluster has at least one wild-type, untreated, detached series with at least 4 ethylene points on one
  time axis, with the cultivar confirmed under the protocol's definition. Clusters with a stated temperature count
  fully; clusters without one count for the test only under the pre-specified temperature-grid robustness rule.
  Go/no-go: with fewer than 3 qualifying clusters, or fewer than 2 development or fewer than 2 test clusters under the
  split rule, stop after Phase 2 and report the honest options (single-lab calibration study labelled as such,
  waiting for more data, or dropping the cultivar). At a no-go, hash and commit the draft protocol and inventory as
  they stand, so a later restart cannot be re-planned around data seen since. With fewer than 3 test clusters on the
  scoring date the result is descriptive only (scored once, reported, no confirmatory verdict), and the Phase 0 page
  says so. A cultivar block may override these counts only where it says so explicitly.
- Prior exposure (Weston et al. 2019): a series counts as seen if it appears in
  `data/experimental/Ethylene_Integrated_536_With_Hue.xlsx`, `data/experimental/ailsa_craig/`,
  `data/metadata/artifact_catalog.json`, `git log --all -- data/`, or if a research note states its outcome. Seen
  series may be used for development, not as primary tests; a test whose qualitative outcome is already known is
  labelled partly exposed and cannot be a primary test. Earlier digitisations may serve as one of the two
  double-digitisation passes, labelled as such, never alone.
</data_rules>

<code_reuse>
Reuse by import what takes data as arguments: all of `model/ailsa_craig/simulate_ac.py` and pure functions elsewhere.
Modules that bind Ailsa Craig data, series lists or paths at module level (`fit_ac.py`, `evaluate_ac.py`,
`baseline_sitar.py`, `score_testA.py`, `gsa_sobol.py` and others) are copied into `model/{PKG}/` (a package with
`__init__.py`); each copy gets a header naming the source file, the source commit and its SHA-256, is logged as a
"pre-planned adaptation", and changes only data and path bindings plus cultivar-specific needs stated in the
protocol. Never edit anything under `model/ailsa_craig/` (several files are frozen and hashed). Data go in
`data/experimental/{PKG}/`, results in `results/{PKG}_*/`, docs in `docs/{SLUG}_*`, tests in `tests/test_{PKG}_*.py`.
</code_reuse>

<independence_between_arms>
A second session runs the same pipeline for another cultivar in parallel from the same tag `{TAG}`. Do not open that
arm's branch, worktree, sealed folder or results, and do not let its results influence this arm's protocol. Both arms
use the same shared code at `{TAG}` and the same Ailsa Craig parent fit.
</independence_between_arms>

<approvals>
Stop, ask the student in chat and wait for a clear yes at: the Phase 0 claim page; the Phase 3 freeze (protocol plus
test list); the other arm's freeze confirmation before the first fit; any Phase 7 fix that changes the frozen
protocol; the Phase 8 scoring approval; a no-go. Also before installing any package, sending or publishing anything
(author emails and the human-expert review email stay drafts, with AI use disclosed), depositing on OSF or Zenodo,
or making anything public. Never delete files (the student's rule for this drive); move superseded files to
`archive/` and log it. Everything else needs no approval: searching, reading, digitising, coding, fitting,
development evaluation, critiques, commits and pushes to this arm's branch.
</approvals>

<git>
Commit and push at each finished step or result, and at least every hour of work, so that the student and any later
session can see exactly where work stopped.
- You are in your own worktree on branch `{SLUG}-tomato`. Never run `git switch` or `git checkout` in the main folder
  `D:\Connor's_Drive\Codex_Editing`; other sessions use it.
- Stage explicit paths only (never `git add .` or a whole folder).
- Commit with `git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit`, a message that
  says what changed and ends with "(AI-written, Claude)", and the trailer line
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Push with `GIT_TERMINAL_PROMPT=0 git push -q -u origin {SLUG}-tomato`.
- Update `docs/{SLUG}_STATUS.md` (step table, latest results, how to resume, what waits on the student) in the same
  commit as any change of state.
- Never commit: the sealed folder, PDFs or other copyrighted papers, publisher supplementary files, secrets, anything
  under `model/hass_direct_ml/`, `docs/hass_direct_ml_STATUS.md` or `reports/SUMMARY.md`.
- Commit while long runs continue; never stop or delay a run to commit. Never rewrite history, force-push, or merge
  into `main` or `ailsa-craig-tomato`.
</git>

<working_rules>
- Python: run scripts with `C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I`, inserting
  `D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages` into `sys.path`, as the Ailsa Craig scripts do (this
  overrides AGENTS.md's interpreter line). Do not touch `.venv_dl` or any running Hass process. Run anything longer
  than about 2 minutes in the background.
- Before running any new method or analysis, add a row to `docs/{SLUG}_deviations_log.md` labelling it pre-planned,
  pre-planned adaptation, repair, post hoc or exploratory. After scoring, every test-data analysis is post hoc and
  never re-scores the verdict.
- Verify every citation by DOI on Crossref (or the publisher or repository record where no DOI exists); label AI-written code and documents; never backdate anything.
- Say "pre-specified, hash-frozen (private-repository timestamp)" rather than "pre-registered" unless the protocol
  has been deposited on an independent registry; offer the student an OSF deposit at each freeze.
- ISEF standard (not entered; used as a quality bar): the student writes the hypothesis, research plan, abstract,
  poster, conclusions and bibliography in their own words, so produce scaffolds, numbers and verified source lists,
  not finished prose for those. Keep `docs/{SLUG}_ai_log.md`: which parts AI wrote, how each was checked, and a
  code-provenance table, so the student can complete an AI prompt log. Any own-experiment prediction is computed from
  the frozen model and hashed before the first measurement.
</working_rules>

<communication>
Report to the student at phase boundaries, on important findings, and at approval points. Lead each report with the
outcome in plain words, then the numbers, then what is not done or not verified.
</communication>

<success_criteria>
The arm is done when Phase 10's end product exists and is committed, or when a go/no-go or an approval point stops
it, with `docs/{SLUG}_STATUS.md` saying exactly why and what the student must decide. Ideas outside this arm (more
cultivars, pooling, own experiments) go into STATUS as proposals, not into this arm's work.
</success_criteria>
<!-- BRIEF END -->

## Cultivar blocks

`{TAG}` for both arms = `cultivar-pipeline-v1` (created by the coordinating session at the commit that adds this v3).

### Micro-Tom: `{SLUG}` = `micro-tom`, `{PKG}` = `micro_tom`, `{INVENTORY_NOTE}` = `micro_tom_inventory.md`

```
{CULTIVAR} = Micro-Tom
Starting inventory (21 rows; figure-only data everywhere). Five clusters have a postharvest series of >= 4 points at
a stated constant temperature: Tsukuba/Okayama (Mitalo, 20 C; Kubo also appears in a Momotaro lead, so record the
cross-cultivar lab), USP Sao Paulo (Tobaruela Fig 6, 22 C; Cruz 2018, 25 C, stage axis), Toulouse (Su 2015, 26 C,
weak), UC Davis (Zhou et al. 2024, doi:10.1093/hr/uhae095, 20 C and 12.5 C, CC BY; axis units and colour metric
unverified; the 12.5 C fruit may duplicate the group's earlier paper) and Akdeniz (Ustun et al. 2025,
doi:10.1007/s13580-025-00740-9, 20 C, 4 points days 5-20, Fig 2 not inspected, data on request). Two clusters have
long series without a stated temperature: Volcani (Kumaran 2025; wild-type cultivar to confirm) and Pisa
(Shiriaev 2023).
Already seen: Mitalo and Tobaruela Fig 1C are in the old integrated cherry-tomato data, so USP and Tsukuba are
development-only. The inventory note states that the 12.5 C UC Davis fruit showed no climacteric peak, so that arm is
partly exposed and cannot be a primary test.
Split (decide by rule in the protocol): development = USP, Tsukuba, Toulouse; test = UC Davis (20 C primary) and
Akdeniz; the protocol must decide, by rule, whether Volcani and Pisa join the test under the temperature-grid
robustness rule. With only UC Davis and Akdeniz, G = 2 and the test is descriptive; say so on the claim page.
Cultivar caveats: Micro-Tom carries the dwarf (d) brassinosteroid mutation, so refit the climacteric-trigger
parameters rather than transferring them. Only Cruz and Bianchetti (USP) report ethylene per gram dry weight;
Tobaruela Fig 6 and Su 2015 print implausible units: one scale per lab and unit basis, or a logged conversion.
Papers not yet opened that may add clusters (metadata only): Muller 2013 (Rosario, possibly multi-temperature),
Luengwilai 2012 (UC Davis), Mubarok 2016 (Tsukuba), Tobaruela 2024 (probable re-use of 2021).
```

### Momotaro: `{SLUG}` = `momotaro`, `{PKG}` = `momotaro`, `{INVENTORY_NOTE}` = `third_cultivar_inventory.md`

```
{CULTIVAR} = Momotaro (definition fixed in the protocol)
Why this cultivar: third after Ailsa Craig and Micro-Tom by the rule independent labs with usable time courses first,
then datasets, then temperature information; Moneymaker and M82 each have one confirmed lab with a detached
wild-type time course.
Starting inventory: one confirmed cluster, NARO NFRI / Chiba / Iwate (Shiina group): Nakamura 2010 (25 C,
individual mature-green fruit, ethylene rate and cumulative ethylene; colour metric unverified) and 2011 (may share
fruit with 2010), Suga 2014 (15/20/25 C), Ciptaningtyas 2020 ('Momotaro York', 12/15/20/25 C) and 2021 (5/15/25 C,
probably the same experiment as 2020; cultivar not stated there). Two probable external clusters: Hokkaido
(Suparlan, Himoto & Itoh 2001, 15/20 C, no DOI; cultivar, air control and point count known only from a search
summary) and Korea (Choi & Bae 2007, 'Supermomotaro', 20 C, no DOI; point count and harvest stage unverified).
Two possible: Okayama (cultivar unverified), Seoul Tech (Park et al. 2016).
Already exposed: the inventory note states Choi & Bae's qualitative outcome (ethylene "rose sharply after 2 days"),
so Korea is partly exposed and cannot be a primary test; decide in the protocol, by rule, whether a partly exposed
cluster may enter a labelled secondary test. The note's advice to read the Hokkaido and Korea papers before freezing
is overridden by the metadata-only rule.
Go/no-go first: Momotaro reaches 3 qualifying clusters only if the protocol's cultivar definition, fixed on breeding
grounds before any test figure is seen, accepts the Momotaro series ('Super Momotaro', 'Momotaro York'), AND the
Hokkaido paper has an air-control series of >= 4 points, AND Choi & Bae has >= 4 points from mature green (checked
by a metadata-only subagent). Because Korea is partly exposed, at least one of Okayama or Seoul Tech must also be
confirmed as a Momotaro-series test cluster by metadata before freezing; otherwise there is one primary test cluster
and the go condition fails. Report the strict 'Momotaro' set as a sensitivity. If the go condition fails, stop after
Phase 2 with the honest options.
Override of <data_rules> for this arm: one development cluster is allowed. Development is calibration only: no
leave-one-lab-out, no tuning and no development-based decision rule (within-lab experiment folds are not
independent). Comparator margins are fixed in the protocol before any data, taken from the Ailsa Craig frozen
margins. The decision rule applies to external clusters only. With at most 2 test clusters the result is
descriptive only (scored once, no confirmatory verdict), and the Phase 0 claim page says so. Any fitted activation
energy is a single-lab estimate unless an external lab reproduces it.
Special value: the only multi-temperature series among the third-cultivar candidates (15/20/25 C and 12-25 C), which
could replace the borrowed avocado activation energies.
Transfer issues: the Japanese series report cumulative ethylene and CIELAB a* or a*/b*; fit interval increments
(differenced cumulative values) against the integrated model output, or model the autocorrelation; the protocol
picks one as primary and the other as a named sensitivity; 5 C showed no
ethylene burst (a stress test, not a fit target).
```
