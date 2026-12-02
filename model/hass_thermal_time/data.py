"""Load the Xavier et al. (2024) Hass ripening labels and run the preregistered integrity check."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / ".venv" / "Lib" / "site-packages"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import xlsx  # noqa: E402

FILE = ROOT / "data" / "external" / "hass_xavier_2024" / "Avocado_Ripening_Dataset.xlsx"
SHA256 = "F8ABEABA6EEDF67869907B3A71EE132CD89B42BB3DCCE6B25DDB22E6269B51A7"
TEMP_C = {"T10": 10.0, "T20": 20.0, "Tamb": 18.7}
PAPER_ALPHA = {"T10": -4.390, "T20": -2.116, "Tamb": -1.929}


def photos() -> pd.DataFrame:
    rows = xlsx.read(FILE)["DATABASE"]
    df = pd.DataFrame(rows[1:], columns=rows[0])
    df = df.rename(columns={"File Name": "file", "Time Stamp": "time", "Storage Group": "group", "Sample": "sample",
                            "Day of Experiment": "day", "Ripening Index Classification": "stage"})
    df["sample"] = df["sample"].astype(int)
    df["day"] = df["day"].astype(int)
    df["stage"] = df["stage"].astype(float)
    df["group"] = df.group.replace({"Tam": "Tamb"})      # file labels the ambient group "Tam"
    df["side"] = df.file.str.split("_").str[3]
    df["fruit"] = df.group + "-" + df["sample"].astype(str)
    return df


def fruit_days(ph=None) -> pd.DataFrame:
    """One row per fruit-day: mean of the two side labels (protocol 'unit')."""
    ph = photos() if ph is None else ph
    return ph.groupby(["fruit", "group", "day"], as_index=False).agg(score=("stage", "mean"), sides=("stage", "size"))


def integrity(ph=None) -> dict:
    """Protocol 'integrity_acceptance': counts and the paper's Eq. 2 slopes (5-stage, through the origin)."""
    ph = photos() if ph is None else ph
    counts = ph.groupby("group").fruit.nunique().to_dict()
    alphas = {}
    for g, d in ph.groupby("group"):
        # Days Left of a photo = first day that photo's fruit-side reaches stage 5, minus the photo day
        first5 = d[d.stage >= 5].groupby(["fruit", "side"]).day.min()
        d = d.join(first5.rename("day5"), on=["fruit", "side"]).dropna(subset=["day5"])
        x, y = d.stage - 5, d.day5 - d.day
        alphas[g] = float((x * y).sum() / (x * x).sum())
    ok_counts = counts == {"T10": 192, "T20": 143, "Tamb": 143}
    ok_alpha = all(abs(alphas[g] - PAPER_ALPHA[g]) <= 0.10 for g in PAPER_ALPHA)
    return dict(n_photos=int(len(ph)), fruit_per_group=counts, alpha_refit=alphas, alpha_paper=PAPER_ALPHA,
                counts_ok=bool(ok_counts), alpha_ok=bool(ok_alpha), accepted=bool(ok_counts and ok_alpha))


if __name__ == "__main__":
    print(json.dumps(integrity(), indent=2))
