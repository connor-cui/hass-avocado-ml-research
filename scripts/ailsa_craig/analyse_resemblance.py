"""Merge the digitised Ailsa Craig ethylene curves and test whether they resemble each other.

Run (the project .venv base interpreter is missing, so borrow its packages):
    $env:PYTHONDONTWRITEBYTECODE="1"
    & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I scripts/ailsa_craig/analyse_resemblance.py

Inputs : data/experimental/ailsa_craig/digitised/*.csv  (schema in EXTRACTION_SPEC.md)
Outputs: data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv  (merged, integrated-workbook format)
         results/ailsa_craig/*.png and *.csv                          (plots and summary tables)

Question answered: do the published curves look like ONE ripening curve with only a time
shift (maturity at harvest / time origin) and a scale (assay and lab differences), plus noise?
That is what a single mechanistic model with per-study initial conditions can absorb.

Simple, stated assumptions:
- Temperature normalisation to 25 C uses Q10 = 2 on the time axis (assumption, not fitted).
- Curve template = asymmetric Gaussian peak plus a baseline. Shapes are compared on each
  study's own peak-normalised scale so every study carries equal weight.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "experimental" / "ailsa_craig"
OUT = ROOT / "results" / "ailsa_craig"
OUT.mkdir(parents=True, exist_ok=True)

ETH = "Ethylene (µL/kg/h)"
TEMP = "Temp (°C)"
Q10 = 2.0
T_REF = 25.0

# User's own cherry-tomato series (different cultivar; reference only, never fitted with AC).
CHERRY = pd.DataFrame({"Time (days)": [0, 3, 5, 7, 9], ETH: [0, 1, 11, 29, 10], TEMP: 25.0})


def load():
    frames = []
    for f in sorted((DATA / "digitised").glob("*.csv")):
        d = pd.read_csv(f, encoding="utf-8")
        d["source_file"] = f.name
        frames.append(d)
    if not frames:
        sys.exit("No digitised CSVs found.")
    d = pd.concat(frames, ignore_index=True)
    d.columns = [c.strip() for c in d.columns]
    for c in ["Time (days)", ETH, TEMP, "Std Dev"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d


def summarise(d):
    rows = []
    for ds, g in d.groupby("Dataset ID", sort=False):
        g = g.dropna(subset=["Time (days)", ETH]).sort_values("Time (days)")
        if g.empty:
            continue
        i = g[ETH].idxmax()
        peak, tpk = g.loc[i, ETH], g.loc[i, "Time (days)"]
        T = g[TEMP].median()
        after = g[g["Time (days)"] > tpk]
        rise = g[g["Time (days)"] <= tpk]
        t10 = rise.loc[rise[ETH] >= 0.1 * peak, "Time (days)"].min() if len(rise) else np.nan
        rows.append({
            "Dataset ID": ds,
            "Reference": g["Reference"].iloc[0],
            "Time origin": g["Time Origin"].iloc[0],
            "Temp C": T,
            "Points": len(g),
            "First day": g["Time (days)"].min(),
            "Last day": g["Time (days)"].max(),
            "Peak uL/kg/h": round(peak, 3),
            "Peak day": tpk,
            "Peak day (25C-equivalent)": round(tpk * Q10 ** ((T - T_REF) / 10), 2),
            "Days 10% to peak": tpk - t10 if pd.notna(t10) else np.nan,
            "Peak captured (points after peak)": len(after),
            "Last value / peak": round(g[ETH].iloc[-1] / peak, 3) if peak > 0 else np.nan,
            "Applicability": g["Applicability"].iloc[0] if "Applicability" in g else "",
        })
    return pd.DataFrame(rows)


# ---------- template model ----------
def template(t, mu, A, sr, sf, b):
    z = np.where(t < mu, (t - mu) / sr, (t - mu) / sf)
    return A * (b + (1 - b) * np.exp(-0.5 * z ** 2))


def prep_series(d):
    """Per study: 25C-equivalent time and peak-normalised ethylene."""
    out = {}
    for ds, g in d.groupby("Dataset ID", sort=False):
        g = g.dropna(subset=["Time (days)"]).sort_values("Time (days)")
        # Shape only: if the rate could not be converted to uL/kg/h, the printed value is still a
        # valid relative measure within one series, so use it after peak normalisation.
        val = g[ETH] if g[ETH].notna().sum() >= 4 else pd.to_numeric(g.get("Original value"), errors="coerce")
        ok = val.notna()
        g, val = g[ok], val[ok]
        if len(g) < 4 or val.max() <= 0:
            continue
        T = g[TEMP].fillna(T_REF).to_numpy()
        t = g["Time (days)"].to_numpy() * Q10 ** ((T - T_REF) / 10)
        y = val.to_numpy() / val.max()
        out[ds] = (t, y)
    return out


# Same measurements appearing twice (do not count them as independent evidence).
DUPLICATES = {"DON14-F6A-WT": "same data as DON13-F5-WT",
              "WAN19-F2C-AC": "re-plot of WAN19-F2B-AC"}
# Plausible shape but implausible absolute level (kept for shape, not for peak heights).
LEVEL_OUTLIERS = {"WAN21B-F2F-WT"}


def axis_type(origin):
    o = str(origin).lower()
    on_vine = any(k in o for k in ["on-vine", "on vine", "on-plant", "on plant", "greenhouse"])
    detached = any(k in o for k in ["after harvest", "harvest/", "detach", "bench", "after transfer",
                                    "after mock", "infiltration", "incubation", "treatment", "held at"])
    if detached and not on_vine:
        return "Detached (days after harvest or treatment)"
    if any(k in o for k in ["pollination", "dpa", "dap", "anthesis", "flowering"]) and "breaker" not in o:
        return "On-vine, days after pollination"
    return "On-vine, days after breaker"


def fit(series, mode, shared=None):
    """mode: 'M0' one curve; 'M1' shift only; 'M2' shift+scale; 'M3' independent."""
    keys = list(series)
    n = len(keys)
    t_pk = np.array([series[k][0][np.argmax(series[k][1])] for k in keys])

    if mode == "M3":
        res = {}
        for k in keys:
            t, y = series[k]
            p0 = [t[np.argmax(y)], 1.0, 2.0, 3.0, 0.05]
            r = least_squares(lambda p: template(t, *p) - y, p0,
                              bounds=([t.min() - 20, 0.1, 0.2, 0.2, 0], [t.max() + 20, 3, 30, 60, 0.9]))
            res[k] = r.x
        return res

    def unpack(p):
        sr, sf, b = (p[0], p[1], p[2]) if shared is None else shared
        q = p[3:] if shared is None else p
        if mode == "M0":
            mus, As = np.full(n, q[0]), np.full(n, q[1])
        elif mode == "M1":
            mus, As = q[:n], np.full(n, q[n])
        else:
            mus, As = q[:n], q[n:2 * n]
        return sr, sf, b, mus, As

    def resid(p):
        sr, sf, b, mus, As = unpack(p)
        return np.concatenate([template(series[k][0], mus[i], As[i], sr, sf, b) - series[k][1]
                               for i, k in enumerate(keys)])

    head = [] if shared is None else None
    p_shape = [2.0, 3.0, 0.05]
    lo_shape, hi_shape = [0.2, 0.2, 0.0], [30, 60, 0.9]
    if mode == "M0":
        q0, lo_q, hi_q = [np.median(t_pk), 1.0], [-30, 0.1], [60, 3]
    elif mode == "M1":
        q0 = list(t_pk) + [1.0]
        lo_q, hi_q = [-30] * n + [0.1], [60] * n + [3]
    else:
        q0 = list(t_pk) + [1.0] * n
        lo_q, hi_q = [-30] * n + [0.1] * n, [60] * n + [3] * n
    if shared is None:
        p0, lo, hi = p_shape + q0, lo_shape + lo_q, hi_shape + hi_q
    else:
        p0, lo, hi = q0, lo_q, hi_q
    r = least_squares(resid, p0, bounds=(lo, hi))
    sr, sf, b, mus, As = unpack(r.x)
    return {k: np.array([mus[i], As[i], sr, sf, b]) for i, k in enumerate(keys)}


def score(series, params):
    rows = []
    for k, (t, y) in series.items():
        yhat = template(t, *params[k])
        ss_res = np.sum((y - yhat) ** 2)
        ss_tot = np.sum((y - y.mean()) ** 2)
        rows.append({"Dataset ID": k, "RMSE (peak-normalised)": np.sqrt(np.mean((y - yhat) ** 2)),
                     "R2": 1 - ss_res / ss_tot if ss_tot > 0 else np.nan})
    return pd.DataFrame(rows)


def pooled_r2(series, params):
    y = np.concatenate([s[1] for s in series.values()])
    yhat = np.concatenate([template(series[k][0], *params[k]) for k in series])
    return 1 - np.sum((y - yhat) ** 2) / np.sum((y - y.mean()) ** 2)


def leave_one_out(series):
    """Fit shared shape on all-but-one study, then fit only shift+scale to the held-out one."""
    rows = []
    for held in series:
        train = {k: v for k, v in series.items() if k != held}
        if len(train) < 2:
            continue
        p = fit(train, "M2")
        sr, sf, b = p[next(iter(p))][2:]
        t, y = series[held]
        r = least_squares(lambda q: template(t, q[0], q[1], sr, sf, b) - y,
                          [t[np.argmax(y)], 1.0], bounds=([-30, 0.1], [60, 3]))
        yhat = template(t, r.x[0], r.x[1], sr, sf, b)
        own = fit({held: series[held]}, "M3")[held]
        rows.append({"Held-out study": held,
                     "RMSE shared shape (shift+scale only)": np.sqrt(np.mean((y - yhat) ** 2)),
                     "RMSE own free fit": np.sqrt(np.mean((y - template(t, *own)) ** 2))})
    return pd.DataFrame(rows)


ON_VINE_OR_UNCLEAR = {"BAR05-F2A-WT", "LI20-F2A-STAGE", "LU01-F6-WT"}


def duplicate_check(d):
    """Flag pairs of series that look like the same measurements reused (e.g. one WT control
    plotted in two papers from the same lab): same time points and values within 5% of peak."""
    rows = []
    series = {}
    for ds, g in d.dropna(subset=["Time (days)", ETH]).groupby("Dataset ID"):
        series[ds] = (g.groupby("Time (days)")[ETH].mean(), g["Lab group"].iloc[0] if "Lab group" in g else "")
    keys = sorted(series)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            sa, la = series[a]; sb, lb = series[b]
            common = sa.index.intersection(sb.index)
            if len(common) < 3 or a.split("-")[0] == b.split("-")[0]:
                continue
            tol = 0.05 * max(sa.max(), sb.max())
            diff = (sa[common] - sb[common]).abs()
            if (diff <= tol).all():
                rows.append({"Series A": a, "Series B": b, "Shared time points": len(common),
                             "Max difference (uL/kg/h)": round(diff.max(), 3), "Lab A": la, "Lab B": lb})
    out = pd.DataFrame(rows, columns=["Series A", "Series B", "Shared time points",
                                      "Max difference (uL/kg/h)", "Lab A", "Lab B"])
    out.to_csv(OUT / "possible_duplicates.csv", index=False, encoding="utf-8-sig")
    print(f"\nPossible duplicate series pairs: {len(out)}")
    if len(out):
        print(out.to_string(index=False))


def main():
    global OUT
    d = load()
    # Keep every digitised row in the merged CSV, but never fit or plot series whose review
    # verdict is Reject (e.g. chilled fruit with no control, wrong cultivar).
    rejected = d["Applicability"].astype(str).str.strip().str.lower().str.startswith("reject")
    if "--detached-only" not in sys.argv:
        d.drop(columns=["source_file"]).to_csv(DATA / "Ailsa_Craig_Integrated.csv", index=False, encoding="utf-8-sig")
    d = d[~rejected & ~d["Dataset ID"].isin(DUPLICATES)]
    d["Axis type"] = d["Time Origin"].map(axis_type)
    # Manual corrections where the time-origin text is ambiguous.
    AXIS_OVERRIDE = {"WU26-F1F-WT": "On-vine, days after pollination"}
    for k, v in AXIS_OVERRIDE.items():
        d.loc[d["Dataset ID"] == k, "Axis type"] = v
    if "--detached-only" not in sys.argv:
        duplicate_check(d)
    if "--detached-only" in sys.argv:
        # Only detached fruit (time = days after harvest/treatment).
        d = d[(d["Axis type"].str.startswith("Detached")) & ~d["Dataset ID"].isin(ON_VINE_OR_UNCLEAR)]
        OUT = OUT / "detached_only"
        OUT.mkdir(parents=True, exist_ok=True)
    summ = summarise(d)
    summ = summ.merge(d.groupby("Dataset ID")["Axis type"].first().reset_index(), on="Dataset ID", how="left")
    summ["Level outlier"] = summ["Dataset ID"].isin(LEVEL_OUTLIERS)
    print("\nSeries by axis type:\n", summ["Axis type"].value_counts().to_string())
    print("Papers:", summ["Dataset ID"].str.split("-").str[0].nunique(), " series:", len(summ))
    summ.to_csv(OUT / "curve_summary.csv", index=False, encoding="utf-8-sig")
    print(summ.to_string(index=False))

    # Colour-only rows (e.g. a* by stage) have no ethylene; keep them in the CSV but not in the plots.
    d = d[d.groupby("Dataset ID")[ETH].transform(lambda s: s.notna().any())]
    ids = list(d["Dataset ID"].dropna().unique())
    palette = plt.cm.tab20(np.linspace(0, 1, 20))
    colours = {k: palette[i % 20] for i, k in enumerate(ids)}
    d_plot = d[~d["Dataset ID"].isin(LEVEL_OUTLIERS)]

    # Fig 1: raw curves
    groups = sorted(d_plot["Axis type"].dropna().unique())
    fig, ax = plt.subplots(1, len(groups), figsize=(6.5 * len(groups), 6), squeeze=False)
    for a, grp in zip(ax[0], groups):
        for ds, g in d_plot[d_plot["Axis type"] == grp].groupby("Dataset ID", sort=False):
            g = g.dropna(subset=["Time (days)", ETH]).sort_values("Time (days)")
            if g.empty:
                continue
            a.errorbar(g["Time (days)"], g[ETH], yerr=g["Std Dev"], fmt="o-", ms=3, capsize=2,
                       color=colours[ds], label=ds, alpha=.8, lw=1)
        if grp.startswith("Detached"):
            a.plot(CHERRY["Time (days)"], CHERRY[ETH], "k*--", ms=10, label="User cherry tomato (25 °C, not AC)")
        a.set(title=grp, xlabel="Days from the study's time origin")
        a.grid(alpha=.2)
        a.legend(fontsize=6, ncol=2, loc="upper right")
    ax[0, 0].set_ylabel("Ethylene (µL/kg/h)")
    fig.suptitle("Digitised Ailsa Craig wild-type ethylene series by time axis")
    fig.text(.5, .01, "Points are digitised from published figures; bars are published error bars (SE or SD). "
             "Duplicates, rejected series and the WAN21B level outlier are not shown.", ha="center", fontsize=8)
    fig.tight_layout(rect=(0, .03, 1, .96))
    fig.savefig(OUT / "fig1_raw_curves.png", dpi=150)
    plt.close(fig)

    # Fig 2: peak-normalised and peak-aligned (25 C-equivalent days)
    series = prep_series(d)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for ds, (t, y) in series.items():
        ax.plot(t - t[np.argmax(y)], y, "o-", ms=4, color=colours[ds], label=ds, alpha=.85)
    ct = CHERRY["Time (days)"].to_numpy(); cy = CHERRY[ETH].to_numpy() / CHERRY[ETH].max()
    ax.plot(ct - ct[np.argmax(cy)], cy, "k*--", ms=10, label="User cherry tomato")
    ax.set(xlabel="25 °C-equivalent days relative to each curve's peak (Q10 = 2 assumed)",
           ylabel="Ethylene / own peak", title="Do the curves share one shape once peaks are lined up?")
    ax.grid(alpha=.2); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(OUT / "fig2_peak_aligned_normalised.png", dpi=150); plt.close(fig)

    # Resemblance models
    if len(series) >= 2:
        models = {m: fit(series, m) for m in ["M0", "M1", "M2", "M3"]}
        names = {"M0": "One shared curve", "M1": "Shared curve + per-study time shift",
                 "M2": "Shared curve + per-study shift and scale", "M3": "Every study fitted separately"}
        comp = pd.DataFrame([{"Model": names[m], "Pooled R2 (peak-normalised)": round(pooled_r2(series, p), 3),
                              "Free parameters": {"M0": 5, "M1": 4 + len(series), "M2": 3 + 2 * len(series),
                                                  "M3": 5 * len(series)}[m]} for m, p in models.items()])
        comp.to_csv(OUT / "resemblance_models.csv", index=False, encoding="utf-8-sig")
        print("\n", comp.to_string(index=False))
        per = score(series, models["M2"]).merge(score(series, models["M3"]), on="Dataset ID", suffixes=(" M2", " M3"))
        shifts = pd.DataFrame([{"Dataset ID": k, "Fitted peak day M2 (25C-eq)": round(v[0], 2), "Scale M2": round(v[1], 3)}
                               for k, v in models["M2"].items()])
        per = per.merge(shifts, on="Dataset ID")
        per.to_csv(OUT / "resemblance_per_study.csv", index=False, encoding="utf-8-sig")
        print("\n", per.round(3).to_string(index=False))
        loo = leave_one_out(series)
        loo.to_csv(OUT / "leave_one_study_out.csv", index=False, encoding="utf-8-sig")
        print("\n", loo.round(3).to_string(index=False))

        # Fig 3: small multiples with shared-shape (M2) and own fit (M3)
        k = len(series); cols = min(4, k); rows = int(np.ceil(k / cols))
        fig, axs = plt.subplots(rows, cols, figsize=(4 * cols, 3.2 * rows), squeeze=False)
        for ax, (ds, (t, y)) in zip(axs.flat, series.items()):
            tt = np.linspace(t.min(), t.max(), 200)
            ax.plot(t, y, "o", color=colours[ds], label="Digitised")
            ax.plot(tt, template(tt, *models["M2"][ds]), "k-", label="Shared shape, own shift+scale")
            ax.plot(tt, template(tt, *models["M3"][ds]), ":", color="grey", label="Own free fit")
            ax.set_title(ds, fontsize=9); ax.grid(alpha=.2)
        for ax in list(axs.flat)[k:]:
            ax.axis("off")
        axs[0, 0].legend(fontsize=7)
        fig.supxlabel("25 °C-equivalent days from the study's time origin")
        fig.supylabel("Ethylene / own peak")
        fig.tight_layout(); fig.savefig(OUT / "fig3_shared_shape_fits.png", dpi=150); plt.close(fig)

    # Fig 4: peak heights
    fig, ax = plt.subplots(figsize=(9, 4.5))
    s = summ.sort_values("Peak uL/kg/h")
    ax.barh(s["Dataset ID"] + "  (" + s["Temp C"].map("{:g} °C".format) + ")", s["Peak uL/kg/h"],
            color=[colours.get(i, "grey") for i in s["Dataset ID"]])
    ax.axvline(29, color="k", ls="--", label="User cherry-tomato peak (29)")
    ax.set(xlabel="Peak ethylene (µL/kg/h)", title="Peak height by study")
    ax.legend(); ax.grid(axis="x", alpha=.2)
    fig.tight_layout(); fig.savefig(OUT / "fig4_peak_heights.png", dpi=150); plt.close(fig)
    print("\nWrote", DATA / "Ailsa_Craig_Integrated.csv", "and figures in", OUT)


if __name__ == "__main__":
    main()
