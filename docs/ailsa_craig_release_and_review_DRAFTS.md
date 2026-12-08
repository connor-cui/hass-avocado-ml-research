# Release, registration and expert review: drafts awaiting the student's decisions (2026-12-08)

AI-written (Claude). **Nothing here has been done.** Each step is public or hard to undo, so each waits for the
student's explicit OK (and an adult where a service requires one; a permanent DOI with a minor's real name needs a
parent's decision). Revised order after the 12-08 critique, private and reversible steps first: (1) licences,
(4) human expert review, (3) freeze test B and deposit it on OSF before re-screening, (2) Zenodo archive, (5) preprint
(check the Journal of Emerging Investigators' preprint policy first). Section numbers below are kept for reference.

**Before any public copy:** scrub personal data. `results/ailsa_craig_release/manifest_personal_data.txt` lists 143
included files containing a name, the Windows username or an email (absolute paths with the drive folder name, git
commit commands with the student's name and noreply address).

## 1. Choose licences (decision)

Recommended:
- **Code: MIT licence.** Short, permissive, standard for research code; PLOS Computational Biology advises against
  Creative Commons licences for software.
- **Own digitised values, tables and figures made by the project: CC BY 4.0**, with every source paper cited
  (`data/experimental/ailsa_craig/source_licences.csv` lists DOIs). Values read off published figures are generally
  treated as facts, but this is not legal advice.
- **Publisher figure crops and overlays:** do not release the 55 images whose source is not CC BY
  (`source_licences_README.md`); CC BY images may be released with attribution.

When decided, the AI can add a `LICENSE` file (MIT text with the student's name and year) and a data licence note.

## 2. Public archive with a DOI (decision; public)

1. Make a public copy containing only `results/ailsa_craig_release/manifest_include.txt` (978 files after the
   default-deny revision of `scripts/ailsa_craig/release_manifest.py`; 150 excluded: Hass work, PDFs and archives,
   publisher article files and supplements, all `source_figures/`, images not cleared as CC BY, superseded files, the
   test-A lock), after the personal-data scrub. The private repository stays private.
2. Tag the release (suggested `ailsa-craig-v1.0`) and archive it on Zenodo (GitHub integration) to get a DOI.
3. Cite that DOI in the manuscript's data and code statement.

Draft `CITATION.cff` (to add at the release, after the student fills the name):

```yaml
cff-version: 1.2.0
message: "If you use this software or data, please cite it as below."
title: "Transferring the Gwanpua et al. (2018) avocado ethylene model to Ailsa Craig tomato: code, data and pre-registered test"
authors:
  - family-names: "<family name>"
    given-names: "<given name>"
version: "1.0"
license: MIT
repository-code: "<public repository URL>"
references:
  - type: article
    title: "Modelling ethylene regulated changes in 'Hass' avocado quality"
    authors:
      - family-names: Gwanpua
      - family-names: Qian
      - family-names: East
    journal: "Postharvest Biology and Technology"
    year: 2018
    doi: "10.1016/j.postharvbio.2017.10.002"
```

## 3. Independent timestamp for the protocols (decision; public)

- Test A: deposit the frozen protocol and `docs/ailsa_craig_protocol_hashes.md` as a plain OSF project or Zenodo
  record (not an OSF "registration"), labelled "archived after scoring; frozen by hash on 2026-12-06 in a private
  repository", so it cannot be mistaken for a pre-registration.
- Test B: register the frozen protocol with OSF's **secondary-data preregistration** template **before any
  re-screening**, answering the data-access questions truthfully (the candidate series were digitised and seen by AI
  agents).

Draft OSF registration summary for test B (edit before use):

> We will test whether a two-state ethylene model transferred from avocado (Gwanpua et al. 2018), as a package with its
> start-stage pooling, forecasts the shape of tomato (cv. Ailsa Craig) climacteric ethylene curves in laboratories not
> used for model development better than a pre-specified shape-invariant (SITAR-type) empirical curve without stage
> information. Unit: independent laboratory. Primary outcomes, tested in sequence: cold-start curve-shape error
> (superiority), then warm-start log error (non-inferiority, margin 10 % of the comparator's development score).
> Analysis: estimation only below 6 laboratories; exact sign-flip test from 6; cumulative e-value across tests. Prior
> exposure: the already-digitised candidate series were seen by AI agents during data collection; only the authors'
> own experiment and later series are unseen. The full protocol and frozen code hashes are attached.

## 4. Human expert review (decision; email stays a draft until approved)

Who: one postharvest physiologist or fruit-quality modeller (university plant science / horticulture department;
a teacher or mentor can broker the introduction). What to send: the claim box (`model/ailsa_craig/README.md`),
the parameter table, Figure 2 (`testA_observed_vs_predicted_x4.png`) and the evidence pack. Ask for 30 minutes or
written comments, and whether they would act as senior author or mentor.

Draft email (send from the student's or school address only after approval; fill the brackets):

> Subject: Request for a short expert review: avocado ethylene model transferred to tomato
>
> Dear Dr [name],
>
> I am a high-school student working on a modelling project and I would value your expert view. With substantial help
> from an AI coding assistant (Claude), which wrote most of the analysis code under my direction, I refitted the
> Gwanpua, Qian & East (2018) avocado ethylene model to published Ailsa Craig tomato ethylene curves and tested it,
> under a protocol fixed and hash-frozen before scoring (in a private repository), on curves from two laboratories
> not used for fitting. It forecast the shape of
> those curves better than averaged empirical curves in both, but two laboratories can only show a direction, and on
> the development data a standard empirical curve did as well or better.
>
> Could you spare 30 minutes, or a few written comments, on whether the model choices and the claim are sound? A
> two-page summary and one figure are attached. [Optional: I am also looking for a mentor who might advise on a
> second test and a small temperature experiment.]
>
> Thank you for considering this.
> [name], [school]

## 5. Formal review route (decision)

- Fastest peer review at the current evidence grade: **bioRxiv preprint** (free, DOI) followed by the **Journal of
  Emerging Investigators** (needs an adult submitter and a mentor as last author; hypothesis-framed).
- Strongest external review of test B before data: **PCI Registered Reports Stage 1** (check it accepts plant
  modelling), with the frozen test-B protocol; it will ask for a bias-control level for existing data, which is
  low here because the candidate series were already seen.
- After test B, with a mentor: **in silico Plants** (requires validation on independent data and open data).

## 6. Installs that would replace in-house approximations (decision per install)

In priority order: R `sitar` or `saemix` (full SITAR / NLME, to check the SciPy SITAR-type fit), a structural
identifiability tool (SIAN or StructuralIdentifiability.jl, to confirm the Vmax-Km_clim non-identifiability
formally), `bayesmeta` or PyMC (Bayesian between-lab summaries for test B).
