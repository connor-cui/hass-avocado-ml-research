"""Cell-level corrections from the 2026-12-05 PDF audit (AI-written, Claude). Every change is logged in
verification/stage1_corrections_log.csv. Files are rewritten only after a byte-identical round-trip check."""
import csv
import io
from pathlib import Path

D = Path(r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig")
LOG = D / "verification" / "stage1_corrections_log.csv"
X3 = ("Excluded from fitting (protocol screen X3, 2026-12-05: fruit kept enclosed without ethylene "
      "scrubbing, see docs/ailsa_craig_protocol_screen.md). Original label: ")
CHY_ERR = ("Not stated for Fig 1f (the 'means +/- SE (n >= 6)' sentence belongs to panel h); Methods: >= 3 "
           "replicates of >= 3 pooled fruits [audit 2026-12-05]")


def fix(row, i):
    """Return list of (column, old, new) edits for one row."""
    d, t = row[i["Dataset ID"]], row[i["Time (days)"]]
    tf = float(t) if t not in ("", None) else None
    out = []

    def set_(col, new):
        if row[i[col]] != new:
            out.append((col, row[i[col]], new))
            row[i[col]] = new
    if d == "BAR12-F4B-AC" and tf in (1.0, 2.0):
        set_("Std Dev", "")
    if d.startswith("CHY24-F1F-") and row[i["Error type"]].startswith("SE (legend"):
        set_("Error type", CHY_ERR)
    if d == "WU26-F2B-CON" and tf == 7.0:
        set_("Ethylene (µL/kg/h)", "6.15")
        set_("Original value", "6.15")
    old = "container air replenished every 12 h (Fig 2 legend) [verification 2026-12-02]"
    if d == "LI20-F2B-AIR" and old in row[i["Notes"]]:
        set_("Notes", row[i["Notes"]].replace(old, "container air replenished every 24 h (Methods; the legend's "
                                                     "12 h refers to propylene) [audit 2026-12-05]"))
    old = ("y-axis label ambiguity (bottom label '0' sits where a linear 2-18 scale gives -2.1); value 0.83 on "
           "the linear scale, 1.43 if the printed '0' is taken literally.")
    if d == "SAL07-F2A-WT" and old in row[i["Notes"]]:
        set_("Notes", row[i["Notes"]].replace(old, "the bottom label '0' is misplaced (it sits at -2 on the "
                                                     "linear scale); the true zero is the unlabelled tick above it "
                                                     "(audit 2026-12-05), so 0.83 stands."))
    if d in ("YOK09-F5-WT-no1MCP", "LI20-F2B-AIR", "WU26-F2B-CON") and not row[i["Applicability"]].startswith("Excluded"):
        set_("Applicability", X3 + row[i["Applicability"]])
    return out


def process(path, bom):
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig" if bom else "utf-8")
    rows = list(csv.reader(io.StringIO(text, newline="")))

    def dump(rs):
        s = io.StringIO()
        csv.writer(s, lineterminator="\r\n" if b"\r\n" in raw else "\n").writerows(rs)
        return (("\ufeff" if bom else "") + s.getvalue()).encode("utf-8")
    assert dump(rows) == raw, f"round-trip changed {path.name}; not editing"
    i = {k: j for j, k in enumerate(rows[0])}
    log = []
    for row in rows[1:]:
        for col, old, new in fix(row, i):
            log.append([path.name, row[i["Dataset ID"]], row[i["Time (days)"]], col, old[:200], new[:200]])
    if log:
        path.write_bytes(dump(rows))
    return log


def main():
    log = process(D / "Ailsa_Craig_Integrated.csv", True)
    for f in ["BAR12", "CHY24", "WU26", "LI20", "SAL07", "YOK09"]:
        log += process(D / "digitised" / f"{f}.csv", False)
    with LOG.open("a", encoding="utf-8", newline="") as fh:
        csv.writer(fh, lineterminator="\r\n" if b"\r\n" in LOG.read_bytes() else "\n").writerows(log)
    for r in log:
        print(r[0], r[1], r[2], r[3])
    print(len(log), "cell edits")


if __name__ == "__main__":
    main()
