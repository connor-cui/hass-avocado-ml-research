"""Error budget on the primary four-lab development set only (no test-A series in any fit).

AI-written (Claude), 2026-12-13. Declared in the deviations log (2026-12-13 23:55). Runs the fixes_lolo base LOLO,
the base in-sample fit, the official v2 cold rule and error_budget_dev with every output redirected to dev4/.

Usage: .venv/Scripts/python.exe -I model/ailsa_craig/error_budget_dev4.py
"""
import os
import sys
from pathlib import Path

os.environ["AC_DEV_SET"] = "screened_x4_20261205"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))

import json  # noqa: E402

from model.ailsa_craig import fixes_insample as I  # noqa: E402
from model.ailsa_craig import fixes_lolo as XP  # noqa: E402
import fixes_lolo as X  # noqa: E402
import fixes_cold_official as O  # noqa: E402
import error_budget_dev as EB  # noqa: E402

DEV4 = X.OUT / "dev4"


def main():
    assert X.F.DEV_SET_ID == "screened_x4_20261205" and not set(X.F.DEV_SERIES) & set(X.F.TEST_A)
    for m in (X, XP, O, EB):
        m.OUT = DEV4
    I.OUT = DEV4 / "insample"
    DEV4.mkdir(parents=True, exist_ok=True)
    if not (DEV4 / "summary_base.json").exists():
        sys.argv = ["fixes_lolo", "base", "--workers", "4", "--starts", "8"]
        X.main()
    if not (I.OUT / "fits.json").exists():
        I.OUT.mkdir(parents=True, exist_ok=True)
        (I.OUT / "fits.json").write_text(json.dumps({"base": I.run(("base", None))}, indent=1, default=float),
                                         encoding="utf-8")
    O.run("base")
    EB.main("base")


if __name__ == "__main__":
    main()
