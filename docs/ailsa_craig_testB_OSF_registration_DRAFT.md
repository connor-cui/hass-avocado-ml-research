# Test B: OSF registration steps (DRAFT, for the student to do)

AI-drafted (Claude), 2026-12-12. Nothing here has been done; registering is a public, hard-to-undo action, so the
student does each step. Protocol section 7 step 1 requires the registration **before** the metadata re-screen (step 2).

## Why

The GitHub push of commit `224fa30` already timestamps the frozen protocol, but the repository is private and git dates
can be edited. An OSF registration is a public, independent, unchangeable timestamp, which is what reviewers expect for a
pre-registered test. With an embargo, nothing (including your name) becomes visible until you lift it.

## Steps

1. Decide with a parent whether your name appears on the registration (it is shown when the embargo lifts). A project
   name without a personal name is acceptable for the embargo period.
2. Sign in to OSF (osf.io) with your own account, or create one yourself. Claude does not create accounts.
3. Create a project, e.g. "Ailsa Craig tomato ethylene model: external test B".
4. Upload these files from commit `224fa30` (download them from GitHub at that commit, so the bytes match the hashes):
   - `docs/ailsa_craig_testB_protocol_FROZEN_20261212.md`
   - `docs/ailsa_craig_testB_search_protocol.md`
   - `docs/ailsa_craig_protocol_hashes.md` (the "Test B: protocol freeze" section lists the SHA-256 of each file)
   - `results/ailsa_craig_testB_search/candidates.csv` and `clusters.csv` (design facts only, no ethylene values)
5. Choose **Registrations > New registration**, the OSF template for **secondary-data preregistration**
   (test B uses published data; check its exact name in OSF's template list, since names change). In each field, point to the section of the frozen protocol that answers it rather than
   rewriting it; state that values from candidate series have not been opened and that the own experiment (test C)
   gets its own addendum before harvest.
6. Set an **embargo** (up to 4 years). Protocol rule: lift it no later than the first public report of any test-B result.
7. Submit. Copy the registration's link and date here, then Claude records it in `docs/ailsa_craig_protocol_hashes.md`
   and `docs/ailsa_craig_STATUS.md` and starts step 2 (metadata re-screen).

Registration link: (to fill in)
Registration date: (to fill in)
