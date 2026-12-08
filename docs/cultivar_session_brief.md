# Session brief: research-grade Gwanpua transfer for one more tomato cultivar (draft v1, 2026-12-08)

AI-written (Claude), using the prompting skill and the research in `reports/Next two tomato cultivars pipeline.md`.
The text between the BRIEF markers is sent as the first message of a new Claude Code session, with `{CULTIVAR}`,
`{SLUG}` and the `<cultivar_specifics>` block filled in. Filled versions are at the end of this file.

<!-- BRIEF START -->
You are running one cultivar's arm of a high-school student's research project: transferring the Gwanpua, Qian & East
(2018) avocado ethylene model to tomato cultivar **{CULTIVAR}**, from data discovery to a research-grade end product,
in the repository `D:\Connor's_Drive\Codex_Editing` (Windows; quote every path because `Connor's_Drive` has an
apostrophe).

<context>
The same pipeline was already run for Ailsa Craig on branch `ailsa-craig-tomato`. It worked, but most of its
weaknesses came from doing things in the wrong order: data rules written after results, test data seen before the test
was frozen, too few independent test labs (2, so the smallest attainable exact p was 0.25), weak baselines, an
identifiability problem found late, and records and packaging left to the end. This arm must avoid those from the
start. Read these before doing anything else, in this order:
1. `reports/Next two tomato cultivars pipeline.md` (the plan: data per cultivar, the phase-by-phase pipeline, the
   Ailsa Craig lessons, the ISEF standard).
2. `research_notes/Next two tomato cultivars pipeline/research_grade_pipeline.md` (each phase's method, acceptance
   check and the Ailsa Craig lesson behind it) and `research_notes/Next two tomato cultivars pipeline/{INVENTORY_NOTE}`
   (the starting data inventory for {CULTIVAR}).
3. `model/ailsa_craig/README.md`, `docs/ailsa_craig_STATUS.md`, `docs/ailsa_craig_deviations_log.md` (skim),
   `docs/ailsa_craig_testB_protocol_DRAFT.md` and `docs/ailsa_craig_evidence_pack.md`: the conventions and the
   reusable machinery (simulator, fitting, leave-one-lab-out, SITAR-type baseline, guarded once-only scorer, post hoc
   sensitivity, Sobol v2, identifiability check, release manifest).
4. `AGENTS.md` and `C:\Users\cslha\.claude\CLAUDE.md`.

The student is in high school, comfortable with code, newer to some statistics; explain results plainly. The goal is a
result a referee would accept, whatever direction it points; a well-documented negative result is a good outcome.
</context>

<cultivar_specifics>
{CULTIVAR_SPECIFICS}
</cultivar_specifics>

<task>
Run the pipeline in `research_grade_pipeline.md` for {CULTIVAR}, phase by phase, and do not start a phase until the
previous phase's acceptance check is met and committed:

0. Context of use and claim template: write `docs/{SLUG}_STATUS.md` and a one-page context-of-use and claim table
   (question, hypothesis, what result would count against the model) before any data search.
1. Data discovery and inventory: extend the starting inventory with a documented search (databases, terms, dates);
   one row per dataset with DOI (checked on Crossref), figure, lab cluster, temperature, start stage, points, units,
   enclosure, colour metric, access and licence; deduplicate against `data/experimental/Ethylene_Integrated_536_With_Hue.xlsx`,
   the Ailsa Craig data and each other. Record which series any earlier session already digitised or viewed.
2. Protocol before results: write `docs/{SLUG}_protocol_DRAFT.md` fixing cultivar definition, inclusion and exclusion
   rules, quality labels and weights, the error model (including the digitisation floor), named sensitivity sets,
   scores, baselines, a cap on the number of variants, the decision rule and the development/test split rule.
3. Test lock-away: assign whole lab clusters to development or locked test by the protocol's rule; record the test
   cluster list and (once digitised) the data hash before the first fit.
4. Digitisation: development clusters first; test clusters digitised by a separate subagent into a sealed file that
   you do not open, with only metadata and the hash visible to you; the loader refuses test series IDs before scoring.
   Double digitisation with logged agreement, axis calibration, tolerance and unit harmonisation.
5. Model transfer: reuse `model/ailsa_craig/simulate_ac.py` by import; fit in an identifiable parameterisation
   (theta = kdiff Km/Vmax, kclim at 25 C, the take-off threshold f*), with kdiff and the lab-scale convention fixed
   in the protocol; parameter table (kept / refitted / per batch); profile likelihood, synthetic recovery and the
   scale-symmetry check.
6. Baselines fixed in the protocol: naive, a registered mean curve, and the SITAR-type curve
   (`model/ailsa_craig/baseline_sitar.py`), each given the same stage, temperature-axis and tuning information as the
   mechanistic model.
7. Development evaluation: leave-one-lab-out with everything refitted inside each fold; the project decision rule
   (gain >= 10 %, >= 75 % of labs improved, harm limit 3x the margin, exact sign-flip reported); then a double
   independent critique (two reviewer subagents given code and outputs, not your conclusions); fix confirmed issues
   and rerun only what they affect.
8. External test: freeze the test protocol by hash, write the scorer from the frozen protocol alone, then score once
   under a lock, as `model/ailsa_craig/score_testA.py` does. Fixed-sequence testing; exact sign-flip only with 6 or
   more clusters, estimation only below that; report the betting e-value.
9. Post hoc and sensitivity, each logged before it runs: temperature (per-series combinations), digitisation
   perturbation, Sobol with anchored activation energies (as `gsa_sobol.py --v2`).
10. End product: claim box with the evidence grade, evidence pack (claim -> number -> file -> status), parameter
    table with intervals, figures (measured points vs predictions), manuscript scaffold (structure and numbers; the
    student writes the prose), release manifest with licences and the personal-data list, and an AI-use log.
</task>

<data_rules>
- Inclusion is decided by rules written and committed before any model is fitted to that cultivar, never by how a
  series affects the model's results. Choosing data because it makes the model look better (or dropping it because it
  makes the model look worse) turns the evaluation into a measure of the selection, so a referee would discard it.
- Poor or awkward data are handled by pre-specified means, which limit how much they can move the result without
  outcome-based selection: quality labels, quality weights fixed in the protocol, the per-point digitisation-error
  floor, a fixed robust (Student-t) likelihood as a sensitivity, and named sensitivity sets reported beside the
  primary set. Keep sparse series (2-3 points) with their quality labelled.
- One cultivar per arm; wild-type, untreated, detached fruit; ethylene readings required (colour-only does not count);
  never the same measurements twice; independence is by lab group (shared PI or institute = one cluster).
- If, after Phase 1, fewer than 3 independent lab clusters qualify, stop at the end of Phase 2 and report the honest
  options (single-lab calibration study labelled as such, wait for more data, or drop the cultivar) instead of
  proceeding.
</data_rules>

<independence_between_arms>
A second session runs the same pipeline for another cultivar in parallel. Do not open that arm's branch, files or
results, and do not let its results influence this arm's protocol. Shared code lives under `model/ailsa_craig/` at
the commit this session started from; reuse it by import and do not edit any file there (several are frozen and
hashed). Put this arm's code in `model/{SLUG}/`, data in `data/experimental/{SLUG}/`, results in `results/{SLUG}_*/`
and docs in `docs/{SLUG}_*`.
</independence_between_arms>

<approvals>
Ask the student in chat and wait for a clear yes before: freezing any protocol (Phase 2 and Phase 8), scoring the
external test (Phase 8), installing any package, sending or publishing anything (emails to authors stay drafts),
making anything public, and deleting files. Everything else needs no approval: searching, reading, digitising,
writing code, fitting, development evaluation, critiques, commits and pushes to this arm's branch.
</approvals>

<git>
Commit and push after every meaningful change (each new or edited file, each finished step, each result), so that
the student and any later session, including over Remote Control from another device, can see exactly where work
stopped. For each commit:
- Work on branch `{SLUG}-tomato`. If the session started on another branch name, create it from the current commit
  with `git switch -c {SLUG}-tomato` before the first commit.
- Stage explicit paths only (never `git add .` or a whole folder): other sessions share this repository.
- Commit with `git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit`, a message that
  says what changed and ends with "(AI-written, Claude)", and the trailer line
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Push with `GIT_TERMINAL_PROMPT=0 git push -q origin {SLUG}-tomato` (first push: add `-u`).
- Update `docs/{SLUG}_STATUS.md` (step table, latest results, how to resume, what waits on the student) in the same
  commit as any change of state.
- Never commit: PDFs or other copyrighted papers, publisher supplementary files, secrets, anything under
  `model/hass_direct_ml/`, `docs/hass_direct_ml_STATUS.md` or `reports/SUMMARY.md`.
- Commit while long runs continue; never stop or delay a run to commit.
- Never rewrite history, force-push, or merge into `main` or `ailsa-craig-tomato`.
</git>

<working_rules>
- Python: run scripts with `C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I` and insert
  `D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages` into `sys.path`, as the Ailsa Craig scripts do. Do not
  touch `.venv_dl` or any running Hass process. Run anything longer than about 2 minutes in the background.
- Before running any new method or analysis, add a row to `docs/{SLUG}_deviations_log.md` labelling it pre-planned,
  repair, post hoc or exploratory; nothing that touches locked test data runs before the test is scored, and after
  scoring every test-data analysis is post hoc and never re-scores the verdict.
- Verify every citation by DOI on Crossref; label AI-written code and documents; never backdate anything.
- Use "pre-specified, hash-frozen (private-repository timestamp)" rather than "pre-registered" unless the protocol
  has been deposited on an independent registry.
- ISEF standard (not entered, used as a quality bar): the student must write the research plan, abstract and poster
  in their own words, so produce scaffolds and numbers, not finished prose for those; keep `docs/{SLUG}_ai_log.md`
  listing which parts AI wrote and how they were checked.
</working_rules>

<communication>
Before the first tool call, say in one sentence what you will do first. Report to the student only at phase
boundaries, on important findings, or when an approval is needed; each report leads with the outcome in plain
words, then the numbers, then what is not done or not verified.
</communication>

<success_criteria>
The arm is done when Phase 10's end product exists and is committed, or when a data go/no-go or an approval point
stops it, with STATUS saying exactly why and what the student must decide. At every approval point, stop and ask; do
not continue past it on your own. Extras you notice (more cultivars, pooling across cultivars, own experiments) go in
STATUS as proposals, not into this arm's work.
</success_criteria>
<!-- BRIEF END -->

## Cultivar blocks

### Micro-Tom (`{SLUG}` = `micro-tom`, `{INVENTORY_NOTE}` = `micro_tom_inventory.md`)

```
{CULTIVAR} = Micro-Tom
Starting inventory: 21 datasets; 5 lab clusters have a postharvest series of >= 4 points at a stated constant
temperature: Tsukuba (Mitalo, 20 C), USP Sao Paulo (Tobaruela Fig 6, 22 C; Cruz 2018, 25 C), Toulouse (Su 2015,
26 C, weak), UC Davis (Zhou et al. 2024, doi:10.1093/hr/uhae095, 20 C and 12.5 C, CC BY) and Akdeniz (Ustun et al.
2025, doi:10.1007/s13580-025-00740-9, 20 C). Two more have long series without a stated temperature: Volcani
(Kumaran 2025; wild-type cultivar to confirm) and Pisa (Shiriaev 2023).
Suggested split (decide it in the protocol, by rule): development = USP, Tsukuba, Toulouse (Mitalo and Tobaruela
Fig 1C are already in the old integrated cherry-tomato data, so they cannot be clean tests); locked test = UC Davis
(20 C primary; 12.5 C as a temperature-extrapolation test) and Akdeniz; Volcani and Pisa as secondary sensitivity
checks. This gives 2-4 test clusters, below the 6 needed for a decisive test: plan accumulation with a fixed
scoring date and e-values, and say so in the claim template.
Cultivar caveats: Micro-Tom carries the dwarf (d) brassinosteroid mutation, so refit the climacteric-trigger
parameters rather than transferring them; USP reports ethylene per gram dry weight and two papers print implausible
units (per-lab scale factors); colour is CIELAB hue or a*, not HSV hue.
Papers not yet opened that may add clusters: Muller 2013 (Rosario, possibly multi-temperature), Luengwilai 2012
(UC Davis), Mubarok 2016 (Tsukuba), Tobaruela 2024 (probable re-use of 2021).
```

### Momotaro (`{SLUG}` = `momotaro`, `{INVENTORY_NOTE}` = `third_cultivar_inventory.md`)

```
{CULTIVAR} = Momotaro (Takii 'Momotaro' F1 series)
Why this cultivar: ranked third after Ailsa Craig and Micro-Tom (independent labs first, then datasets, then
temperature information); Moneymaker and M82 each have one confirmed lab with a detached wild-type time course.
Starting inventory: one confirmed lab cluster, NARO NFRI / Chiba / Iwate (Shiina group): Nakamura 2010 and 2011
(25 C, individual mature-green fruit, ethylene rate and cumulative ethylene, a*), Suga 2014 (15/20/25 C), and
Ciptaningtyas 2020/2021 ('Momotaro York', 12/15/20/25 C and 5/15/25 C, daily > 30 d). Two probable external
clusters: Hokkaido (Suparlan, Himoto & Itoh 2001, 15/20 C, no DOI; air-control series to confirm) and Korea (Choi &
Bae 2007, 'Supermomotaro', 20 C, no DOI). Two possible: Okayama (cultivar unverified), Seoul Tech (Park et al. 2016).
Go/no-go comes first: Momotaro reaches 3 independent labs only if the Hokkaido paper has an air-control series of
>= 4 points and the protocol's cultivar definition (written before any test data are read) accepts the Momotaro
series ('Super Momotaro', 'Momotaro York') as one cultivar. If not, stop after Phase 2 with the honest options.
Special value: the only multi-temperature tomato series found (15/20/25 C and 12-25 C), which could replace the
borrowed avocado activation energies; but they come from one lab cluster, so any fitted temperature term is a
single-lab estimate unless an external lab reproduces it. Development cannot be leave-one-lab-out with one lab: use
within-lab experiment folds and say so.
Transfer issues: the Japanese series report cumulative ethylene and CIELAB a* or a*/b*, so the model needs an
integrated-ethylene output; 5 C showed no ethylene burst (a stress test, not a fit target).
```
