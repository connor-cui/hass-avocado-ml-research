"""Shape score against the number of early measurements k = 0-3 (exploratory; design in the deviations log,
2026-12-13). k = 0 is the cold start; for k >= 1 the model refits f0 and lab scale and SITAR its shift and size to
the first k points, with the declared warm-task priors. All k are scored on the same points (index >= 3).

    python -I scripts/micro_tom/early_points_mt.py --tag lolo_primary_mt
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.micro_tom import diagnostics_mt as D  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402

OUT = ROOT / "results" / "micro_tom_fit"
FIRST_SCORED = 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="lolo_primary_mt")
    a = ap.parse_args()
    series_all = F.load_series(sets_mt.SETS["primary"])
    by_id = {s["id"]: s for s in series_all}
    rows = []
    for p in sorted(OUT.glob(f"lolo_{a.tag}_P*.json")):
        fold = json.loads(p.read_text())
        prob, x = D.rebuild(fold, series_all)
        shared, _, _ = prob.unpack(x)
        train = [s for s in series_all if s["id"] in fold["train"]]
        trax = E.with_axis(train)
        sit = E.fit_sitar_rule(trax)
        for sid in fold["test"]:
            ser = by_id[sid]
            if len(ser["t"]) < FIRST_SCORED + 2:
                continue
            frows = [r for r in fold["rows"] if r["series"] == sid]
            r = frows[len(frows) // 2]
            T, gap = r["T"], r["pooled_gap"]
            y, c = ser["y"][FIRST_SCORED:], ser["c"]
            for k in range(0, 4):
                if k == 0:
                    mp = E.mech_cold(prob, shared, gap, ser, T)
                    sp = E.sitar_cold(sit, trax, ser, T)[0]
                else:
                    mp = E.mech_warm(prob, shared, ser, T, k_fit=k)
                    sp = E.sitar_warm(sit, ser, T, k_fit=k)
                rows.append({"held": fold["held"], "series": sid, "k": k,
                             "model": E.shape(y, np.asarray(mp)[FIRST_SCORED:], c),
                             "sitar": E.shape(y, np.asarray(sp)[FIRST_SCORED:], c),
                             "flat": E.naive_shape(y, c)})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"early_points_{a.tag}.csv", index=False)
    lab = df.groupby(["k", "held"])[["model", "sitar", "flat"]].mean()
    summ = lab.groupby("k").mean()
    print(df.round(3).to_string())
    print(lab.round(3).to_string())
    print("mean over labs:\n", summ.round(3).to_string())
    (OUT / f"early_points_{a.tag}.json").write_text(json.dumps(
        {"mean_over_labs": {int(k): v for k, v in summ.round(4).to_dict(orient="index").items()},
         "by_lab": {f"{k}|{h}": v for (k, h), v in lab.round(4).to_dict(orient="index").items()},
         "first_scored_index": FIRST_SCORED}, indent=1))


if __name__ == "__main__":
    main()
