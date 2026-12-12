"""FIT-ALL competitor: the database test's FIT form (y_c = -b*x1_c - k*x2_c, x1=(rT-20)/10, x2=sd*2**((sT-20)/10))
least-squares on block-centred observations from ALL 13 development S sources (and the 1 dev T block). Frozen here.
AI-written (Claude).  python fit_fitall.py -> fitall.json"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hass_database_test"))
import score_database as S
rows, _ = S.load_rows(str(S.ROOT / "data/hass_ripening_db/merged/ripening_times_analysis.csv"), str(S.HERE / "lot_assignment.csv"))
rows = S.collapse(rows)
allb = S.blocks(rows, "S") + S.blocks(rows, "T")
coef = S.fit_loso(allb, left_out="__none__")
json.dump(dict(coef=coef.tolist(), features="[(rT-20)/10, sd*2**((sT-20)/10)]", n_blocks=len(allb)), open(HERE / "fitall.json", "w"), indent=1)
print(coef)
