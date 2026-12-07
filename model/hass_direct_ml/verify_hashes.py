"""Reproduction check (7 Dec 2026): recompute the SHA-256 of every file named in prerun_hashes*.json and compare it with
the hash stamped before scoring. Also re-runs the cheap post hoc equivalence analysis from saved scorecards.
Reads only; refits nothing. AI-written (Claude).   python verify_hashes.py   -> results_equivalence/hash_check.json
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def entries(d: dict):
    """Yield (filename, stamped_hash) for both formats used in this folder."""
    if "protocol_sha256" in d:
        yield d.get("file") or d.get("archived_copy"), d["protocol_sha256"]
    for k, v in d.items():
        if k.endswith((".json", ".py", ".csv", ".npz")) and isinstance(v, str) and len(v) == 64:
            yield k, v
        if k.endswith("_sha256") and k != "protocol_sha256" and isinstance(v, str):
            yield k[: -len("_sha256")] + ".py", v


def main():
    rows, ok_all = [], True
    for hf in sorted(HERE.glob("prerun_hashes*.json")):
        d = json.loads(hf.read_text(encoding="utf-8"))
        for name, h in entries(d):
            p = HERE / name
            now = sha(p) if p.exists() else None
            ok = now == h
            ok_all &= ok
            rows.append(dict(hash_file=hf.name, file=name, stamped=d.get("stamped_utc"), match=ok,
                             missing=now is None))
            print(f"{'OK  ' if ok else 'DIFF'} {hf.name:45s} {name}")
    # a mismatch is acceptable only if a LATER stamp of the same file matches (a disclosed, re-hashed change)
    for r in rows:
        if not r["match"] and not r["missing"]:
            later = [q for q in rows if q["file"] == r["file"] and q["match"] and str(q["stamped"]) > str(r["stamped"])]
            r["superseded_by"] = later[0]["hash_file"] if later else None
    ok_all = all(r["match"] or r.get("superseded_by") for r in rows)
    for r in rows:
        if r.get("superseded_by"):
            print(f"NOTE {r['hash_file']}: {r['file']} changed after this stamp; re-stamped in {r['superseded_by']} "
                  f"(see the study's deviations file)")
    out = HERE / "results_equivalence"
    out.mkdir(exist_ok=True)
    (out / "hash_check.json").write_text(json.dumps(dict(all_match=ok_all, files=rows), indent=2), encoding="utf-8")
    print("every stamped file matches its stamp or a later re-stamp:", ok_all)
    import posthoc_equivalence
    posthoc_equivalence.main()


if __name__ == "__main__":
    main()
