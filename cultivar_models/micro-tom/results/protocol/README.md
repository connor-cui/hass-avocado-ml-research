# Phase 2 inclusion check (protocol section 14)

AI-written (Claude), 2026-12-13.
- `inclusion_list_main.csv` is the main session's list: the class and role of every inventory series under protocol
  draft v0.4. It was committed BEFORE the independent subagent ran.
- `inclusion_list_independent.csv` is the subagent's list, made from the protocol and the inventory files only.
- `inclusion_check_differences.md` compares them. Each difference is resolved by rewording a rule, never by moving a
  series by hand.
