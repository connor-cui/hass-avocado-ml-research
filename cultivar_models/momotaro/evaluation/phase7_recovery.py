"""E1 criterion 4: synthetic recovery at the primary fit's values (frozen protocol section 7; momotaro/recovery.py).
AI-written (Claude), 2026-12-13.

Same replicate function, truths, seeds and rule as `momotaro.recovery` (50 replicates per truth; profile interval
on the first 20). Differences are bookkeeping only: rows are appended as each replicate finishes (resumable: a
(truth, rep) already saved is skipped), and the 60 coverage replicates run first so coverage is known early.
Needs results/phase6/primary_fit.json (Phase 6) and the gate record.
Usage: python -I evaluation/phase7_recovery.py [workers] | summary
Output: results/phase6/recovery_criterion4.jsonl, results/phase6/recovery_criterion4_summary.json
"""
import sys, json, os
from concurrent.futures import ProcessPoolExecutor, as_completed
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
from momotaro import fit as FT, data as D, recovery as R

P6 = os.path.join(ARM, "results", "phase6")
ROWS = os.path.join(P6, "recovery_criterion4.jsonl")
SUMMARY = os.path.join(P6, "recovery_criterion4_summary.json")


def load_rows():
    if not os.path.exists(ROWS): return []
    keep = {}
    for l in open(ROWS, encoding="utf-8"):
        if l.strip():
            r = json.loads(l); keep.setdefault((r["truth"], r["rep"]), r)
    return list(keep.values())


def fail_already_fixed(rows):
    """Truths at which criterion 4 has failed whatever the remaining replicates show (deviations log, 12-13 18:45):
    more than 5 failed or non-positive-definite replicates, or more than 3 of the first 20 not covering."""
    fixed = {}
    for ea in R.TRUTHS:
        rs = [r for r in rows if r["truth"] == ea]
        n_failed = sum(not (r.get("success") and r.get("hessian_pd")) for r in rs)
        n_missed = sum(not r.get("covers") for r in rs if r["rep"] < R.N_COVER)
        if n_failed > 5 or n_missed > R.N_COVER - 17:
            fixed[str(ea)] = {"failed": n_failed, "missed_of_first_20": n_missed}
    return fixed


def summarise():
    rows = load_rows(); s = R.summarise(rows); s["n_rows"] = len(rows)
    s["fail_already_fixed_at"] = fail_already_fixed(rows)
    json.dump(s, open(SUMMARY, "w"), indent=1); print(json.dumps(s, indent=1))


def main():
    if not os.path.exists(os.path.join(P6, "GATE_OPEN.json")):
        raise SystemExit("fit gate closed")
    if sys.argv[1:2] == ["summary"]:
        summarise(); return
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    prim = json.load(open(os.path.join(P6, "primary_fit.json")))["primary"]["params"]
    ser = D.load_development(); spec = FT.Spec()
    done = {(r["truth"], r["rep"]) for r in load_rows()}
    order = [(ti, rep) for rep in range(R.N_COVER) for ti in range(len(R.TRUTHS))] + \
            [(ti, rep) for rep in range(R.N_COVER, R.N_REP) for ti in range(len(R.TRUTHS))]
    jobs = [(ser, prim, spec, ti, rep) for ti, rep in order if (R.TRUTHS[ti], rep) not in done]
    print("jobs", len(jobs), flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for f in as_completed([ex.submit(R.replicate, j) for j in jobs]):
            row = f.result()
            with open(ROWS, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, default=float) + "\n")
            print(json.dumps({k: row.get(k) for k in ("truth", "rep", "ea_mode", "prof_lo", "prof_hi", "covers", "error")}), flush=True)
    summarise()


if __name__ == "__main__":
    main()
