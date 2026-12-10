"""Momotaro arm of the tomato ethylene project (AI-written code, Claude, 2026-12-10).

Implements the frozen protocol `docs/momotaro_protocol_FROZEN_20261210.md`. Shared code is imported from
`model/ailsa_craig/` (never edited). Section numbers in docstrings refer to the frozen protocol.
"""
import sys
from pathlib import Path

VENV = r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages"
if VENV not in sys.path:
    sys.path.insert(0, VENV)

ARM = Path(__file__).resolve().parents[1]          # cultivar_models/momotaro
ROOT = ARM.parents[1]                              # repository (worktree) root
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
