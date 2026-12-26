"""Dry-run release manifest for the Momotaro arm (brief Phase 10). AI-written (Claude), 2026-12-26.

Writes lists only; copies, publishes, edits or deletes nothing. The repository has been public since 2026-12-20, so
this records what a tidy release would keep, what it would leave out and which personal details are already in the
tracked files. Any scrub of those details is the student's decision (hashed files cannot change before the external
check is scored, and history is never rewritten).
Rules: scope is the tracked files under cultivar_models/momotaro/; never PDFs, archives, publisher article files
(.html, .xml), Word files, or anything under a sealed folder; digitised data are listed with their source licence.
The personal terms to search for are read from a local file outside the repository (one "label<TAB>term" per line),
so this public script holds none of them.
Output: results/phase10/release_manifest.json
Usage: python -I evaluation/release_manifest.py [terms_file]
"""
import sys, json, re, subprocess
from pathlib import Path

ARM = Path(__file__).resolve().parents[1]
ROOT = ARM.parents[1]
NEVER_EXT = (".pdf", ".zip", ".7z", ".gz", ".tar", ".rar", ".html", ".htm", ".xml", ".docx", ".doc")
TERMS = ROOT.parents[2].parent / "Codex_Editing_downloads" / "momotaro" / "personal_terms.txt"
EMAIL = re.compile(r"[\w.+-]+@(?!users\.noreply)[\w-]+\.[a-z]{2,}", re.I)


def personal_patterns(path):
    pats = {"e-mail address": EMAIL}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "\t" in line:
                label, term = line.split("\t", 1)
                pats[label.strip()] = re.compile(re.escape(term.strip()), re.I)
    return pats


SOURCES = [{"series": "A1-F2-T1..T5", "paper": "Nakamura et al. 2010, Food Preservation Science 36(2):67-74",
            "doi": "10.5891/jafps.36.67"},
           {"series": "A3-F2-15C/20C/25C", "paper": "Suga et al. 2014, Food Preservation Science 40(6):279-284",
            "doi": "10.5891/jafps.40.279"}]
LICENCE_NOTE = ("No licence field in Crossref and J-STAGE terms not checked (data/inventory/design_D3.csv). The "
                "repository holds only digitised point values and generated figures, no page or figure crops.")


def main():
    terms = Path(sys.argv[1]) if len(sys.argv) > 1 else TERMS
    patterns = personal_patterns(terms)
    files = subprocess.run(["git", "ls-files", "--", str(ARM)], cwd=ROOT, capture_output=True, text=True,
                           check=True).stdout.splitlines()
    hashed = set(json.load(open(ARM / "results" / "external" / "SCORER_HASHES.json", encoding="utf-8"))["files"])
    include, exclude, personal = [], [], {}
    for f in files:
        low = f.lower()
        if low.endswith(NEVER_EXT) or "/sealed/" in low:
            exclude.append(f)
            continue
        include.append(f)
        try:
            text = (ROOT / f).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        for label, pat in patterns.items():
            n = len(pat.findall(text))
            if n:
                personal.setdefault(f, {})[label] = n
    out = {"note": __doc__, "n_tracked": len(files), "include": include, "exclude": exclude,
           "data_sources": SOURCES, "licence_note": LICENCE_NOTE,
           "personal_data": {"searched_for": sorted(patterns), "files": personal, "n_files": len(personal),
                             "hashed_files_affected": sorted(set(personal) & hashed),
                             "also_public_outside_files": "commit author name and no-reply address in git history"},
           "release_steps_needing_the_student": ["check the J-STAGE terms of use for the two source papers",
                                                 "decide whether to scrub the personal details listed here "
                                                 "(after the external check, because hashed files are affected)",
                                                 "choose a licence for the code and digitised data"]}
    dest = ARM / "results" / "phase10" / "release_manifest.json"
    dest.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({"tracked": len(files), "include": len(include), "exclude": len(exclude),
                      "files_with_personal_details": len(personal),
                      "hashed_files_affected": out["personal_data"]["hashed_files_affected"]}, indent=1))


if __name__ == "__main__":
    main()
