"""Item 4 freeze (AI-written, Claude, 12 Dec 2026). Freezes central predictions of the FROZEN M0 and of the candidate
storage term E-AGE for every condition the sealed groups' METHODS-LEVEL designs could need (design fields from
data/hass_ripening_db/sources.csv only; no sealed value has been extracted or read).
  - Dixon 2008: storage 1-5 C x 14/28 d, ripening 19.5 C (+ unstored).
  - Vazquez-Lopez 2022: 8 C air x 8/16/24/32 d; ripening T "probably 21" -> frozen for 20, 21, 22 C.
  - Rodriguez Alarcon 2021: constant 4, 10, 22 C (unstored).
E-AGE (candidate): storage advances ripening by t_eq = KAPPA * sd * 2**((sT-20)/10) days-at-20 C; post-storage days
  = M0_unstored(rT) * max(1 - t_eq / M0_unstored(20), 0), floored at 0.5 d by the scorer. KAPPA was fitted on the 13
  development sources (database S blocks, all already scored) by fit_kappa.py. Uses M0 central, chamber 0.0.
  python freeze_sealed.py -> frozen_sealed.json
"""
import hashlib, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hass_database_test"))
sys.path.insert(0, str(HERE.parent / "hass_blind_holdout"))
import freeze_database as FD  # noqa: E402  (same machinery and 120 s wall-clock limit as the database test)
import freeze_grid as G  # noqa: E402
import freeze_holdout as F  # noqa: E402

COND = ([(sT, sd, 19.5) for sT in (1, 2, 3, 4, 5) for sd in (14, 28)] +
        [(8, sd, rT) for sd in (8, 16, 24, 32) for rT in (20, 21, 22)] +
        [(None, 0, rT) for rT in (4, 10, 19.5, 20, 21, 22)])


def main():
    kappa = json.loads((HERE / "kappa.json").read_text(encoding="utf-8"))["kappa"]
    jobs = [(-1, G.CP, G.CE, ch, [rT], sT, sd) for (sT, sd, rT) in COND for ch in F.FP.CHAMBER_UL_L]
    m0 = {}
    with ProcessPoolExecutor(max_workers=int(os.environ.get("FREEZE_WORKERS", "2"))) as ex:
        for args, (i, ch, v, to) in zip(jobs, ex.map(FD.job, jobs)):
            m0[f"{FD.key((args[5], args[6], args[4][0]))}|c{ch}"] = None if (to or v != v) else float(v)
    D20 = m0["none_0_20|c0.0"]
    eage = {}
    for (sT, sd, rT) in COND:
        base = m0[f"{FD.key((None, 0, rT))}|c0.0"]
        if sT is None:
            eage[FD.key((sT, sd, rT))] = base
        else:
            teq = kappa * sd * 2 ** ((sT - 20) / 10)
            eage[FD.key((sT, sd, rT))] = base * max(1 - teq / D20, 0.0)
    out = dict(frozen_utc=datetime.now(timezone.utc).isoformat(), kappa=kappa, D20_M0=D20, M0_central=m0, EAGE_central=eage,
               note="Central predictions (days after transfer to ripening). Frozen before any sealed value was extracted.")
    (HERE / "frozen_sealed.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
