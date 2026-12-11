"""Sealing draw (protocol_database.json 'sealing_rule'; deviations_database.json). AI-written (Claude).
Applies the pre-logged rules to sealing_eligible.txt, then draws the sealed set with numpy default_rng(20261211).
  python sealing_draw.py -> sealed.json
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RULE_EXCLUDED = {
    "DG_CamposGutierrez2020_UNALM": "deviation 2: full text never obtained",
    "DG_UTN_Ecuador_firmness": "deviation 2: download failed (empty folder)",
    "DG_Fuentealba2022_CAblackspot": "deviation 4: may share fruit/trial with Uarrota 2022 (exposed); conservatively not blind",
}


def main():
    elig = sorted(l.strip() for l in (HERE / "sealing_eligible.txt").read_text(encoding="utf-8").splitlines() if l.strip())
    pool = [g for g in elig if g not in RULE_EXCLUDED]
    rng = np.random.default_rng(20261211)
    perm = [pool[i] for i in rng.permutation(len(pool))]
    k = max(3, round(0.2 * len(pool)))
    sealed = sorted(perm[:k])
    out = dict(drawn_utc=datetime.now(timezone.utc).isoformat(), seed=20261211, eligible_listed=elig, rule_excluded=RULE_EXCLUDED,
               pool=pool, permutation=perm, n_sealed=k, sealed=sealed,
               sealed_sha256=hashlib.sha256("\n".join(sealed).encode()).hexdigest(),
               rule="Sealed groups' results are not opened by anyone until a future preregistered test. Their source files on D: stay unopened beyond Methods.")
    (HERE / "sealed.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(dict(pool=len(pool), n_sealed=k, sealed=sealed), indent=1))


if __name__ == "__main__":
    main()
