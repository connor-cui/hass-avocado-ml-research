"""Phase 10 tables and figures from saved results (no fitting, no sealed data). AI-written (Claude), 2026-12-26.

Reads results/phase6 (primary fit, fallback, profiles, recovery rows, multi-start profile check) and the development
CSVs; writes results/phase10/: parameter_table.csv and .json, one CSV of plotted numbers per figure, and
fig1_fits.png (measured points against the primary fit and the E2 calibration fallback), fig2_ea_profile.png
(real-data Ea profile from the multi-start check), fig3_takeoff.png (take-off threshold against Ea) and
fig4_recovery.png (criterion-4 replicate intervals).
Usage: python -I evaluation/phase10_products.py
"""
import sys, json, csv, os
from pathlib import Path
ARM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ARM))
import momotaro  # noqa: F401
import numpy as np
from scipy.optimize import brentq
from scipy.special import expit
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from momotaro import fit as FT, data as D, model as M
from model.ailsa_craig import simulate_ac as S

P6 = ARM / "results" / "phase6"
OUT = ARM / "results" / "phase10"
INK, INK2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "text.color": INK, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.dpi": 160})


def jsonl(name):
    path = P6 / name
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()] if path.exists() else []


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


def parameter_table(pf):
    prim, fb, e2 = pf["primary"]["params"], pf["fallback"]["params"], pf["e2_refit"]["params"]
    prof = {"ea": pf["profile_ea"], "log_theta": pf["profile_log_theta"], "log_kclim": pf["profile_log_kclim"]}
    natural = {"log_theta": ("theta25 (kdiff Km / Vmax at 25 C)", "d-1", np.exp),
               "log_kclim": ("kclim at 25 C", "d-1", np.exp), "ea": ("Ea_clim", "kJ mol-1", float),
               "ls:DEV": ("lab scale (all development series)", "-", np.exp),
               "log_sigma": ("residual SD, log(y + 0.1)", "-", np.exp)}
    rows = []
    for k in prim:
        if k.startswith("f0:"):
            label, unit, tf = f"starting climacteric state f0, lot {k[3:]}", "-", expit
        else:
            label, unit, tf = natural[k]
        row = {"parameter": label, "unit": unit, "primary_estimate": float(tf(prim[k]))}
        if k in prof:
            lo, hi = prof[k]["lo"], prof[k]["hi"]
            row["primary_95_profile"] = (f"{tf(lo):.4g}{' (cut at bound)' if prof[k]['cut_lo'] else ''} to "
                                         f"{tf(hi):.4g}{' (cut at bound)' if prof[k]['cut_hi'] else ''}")
        else:
            row["primary_95_profile"] = "not profiled"
        row["primary_at_bound"] = bool(pf["primary"]["at_bound"].get(k, False))
        row["fallback_estimate"] = float(tf(fb[k])) if k in fb else None
        row["fallback_status"] = ("fixed (avocado value)" if k == "ea" else "fixed (Ailsa Craig value)"
                                  if k == "log_theta" else "fitted")
        row["fallback_95_profile"] = "fixed" if k in ("ea", "log_theta") else "not profiled"
        row["e2_refit_estimate"] = float(tf(e2[k])) if k in e2 else None
        rows.append(row)
    kc = [r for r in rows if r["parameter"].startswith("kclim")][0]
    kc["fallback_95_profile"] = ("stored -0.533 to 0.035 (log) is invalid (worse local optimum); independent "
                                 "recomputation about exp(-0.40) to exp(-0.21) = 0.67 to 0.81, see deviations log 12-15")
    rec = jsonl("recovery_criterion4.jsonl")
    recovery = {}
    for truth in (35.0, 59.0, 90.0):
        rs = [r for r in rec if r["truth"] == truth]
        recovery[str(truth)] = {"replicates": len(rs), "estimates": [round(r["ea_mode"], 2) for r in rs],
                                "estimate_over_truth": [round(r["ea_mode"] / truth, 2) for r in rs],
                                "intervals_containing_truth": int(sum(r["prof_lo"] <= truth <= r["prof_hi"] for r in rs))}
    fixed = {"kdiff at 25 C (d-1)": M.KDIFF25, "Km_clim (mol m-3)": M.KM_CLIM, "Ea of kdiff (J mol-1)": S.EA_DIFF,
             "Ea of Vmax (J mol-1)": S.EA_VMAX, "initial efflux phi0 (nmol kg-1 s-1)": S.PHI0_NMOL,
             "fruit density (kg m-3)": S.RHO_TOMATO, "log offset c in log(y + c)": D.C_LOG,
             "Ailsa Craig theta25 (prior centre, fallback value)": M.AC["theta25"],
             "Ailsa Craig kclim25 (prior centre)": M.AC["kclim25"], "Ea_clim prior": "N(59, 20^2) kJ mol-1"}
    return rows, recovery, fixed


def dense_series(ser, n=241):
    out = []
    for s in ser:
        t = np.linspace(0.0, float(np.max(s["t"])), n)
        out.append({**s, "t": t})
    return out


def fig_fits(pf, ser):
    dense = dense_series(ser)
    spec = FT.Spec()
    preds = {"primary": FT.predict_all(pf["primary"]["params"], dense, spec),
             "fallback": FT.predict_all(pf["fallback"]["params"], dense, spec)}
    rows = []
    fig, axes = plt.subplots(2, 4, figsize=(11, 5.4), sharey=False)
    for ax, s, d in zip(axes.ravel(), ser, dense):
        ax.plot(d["t"], preds["fallback"][s["id"]], color=ORANGE, lw=1.6, label="E2 fallback (Ea 59, kept)")
        ax.plot(d["t"], preds["primary"][s["id"]], color=BLUE, lw=1.6, label="Primary fit (Ea 20.3)")
        ax.plot(s["t"], s["y"], "o", ms=4.5, color=INK, mec=SURFACE, mew=0.8, label="Measured (digitised)")
        ax.set_title(f"{s['id']}  ({s['temp_c']:.0f} °C)", fontsize=8.5, color=INK)
        ax.set_xlabel("Days from harvest")
        for t, y in zip(s["t"], s["y"]):
            rows.append({"series": s["id"], "kind": "measured", "t_d": float(t), "y_uL_kg_h": float(y)})
        for key in preds:
            for t, y in zip(d["t"][::8], preds[key][s["id"]][::8]):
                rows.append({"series": s["id"], "kind": key, "t_d": float(t), "y_uL_kg_h": float(y)})
    for ax in axes[:, 0]:
        ax.set_ylabel("Ethylene (µL kg⁻¹ h⁻¹)")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles[::-1], labels[::-1], loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.text(0.5, -0.01, "Lines are model predictions (lab-scaled); dots are digitised published points. "
             "A1 = Nakamura et al. 2010, A3 = Suga et al. 2014.", ha="center", color=INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    fig.savefig(OUT / "fig1_fits.png", bbox_inches="tight"); plt.close(fig)
    write_csv(OUT / "fig1_fits.csv", rows)


def fig_profile():
    rows = [r for r in jsonl("profile_starts_check.jsonl") + jsonl("profile_starts_decisive.jsonl") if r["data"] == "real"]
    best = min(r["objective"] for r in rows)
    eas = sorted({r["ea_fixed"] for r in rows if r["ea_fixed"] is not None})
    dev = [min(r["objective"] for r in rows if r["ea_fixed"] == e) - best for e in eas]
    i = int(np.searchsorted(np.array(dev) > 1.92, True))
    upper = eas[i - 1] + (1.92 - dev[i - 1]) * (eas[i] - eas[i - 1]) / (dev[i] - dev[i - 1])
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    ax.plot(eas, dev, "-o", color=BLUE, lw=1.6, ms=5, mec=SURFACE, mew=0.8)
    ax.axhline(1.92, color=INK2, lw=1, ls="--")
    ax.text(eas[-1], 1.92 + 0.8, "95 % cut (1.92)", ha="right", color=INK2, fontsize=8)
    ax.annotate(f"upper limit {upper:.1f}", (upper, 1.92), xytext=(20.5, 9), color=INK, fontsize=8,
                arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.8})
    ax.annotate("avocado value 59", (59, dev[-1]), xytext=(42, dev[-1] - 1), color=INK, fontsize=8,
                arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.8})
    ax.set_xlabel("Ea_clim held fixed (kJ mol⁻¹); 20 is the lower bound")
    ax.set_ylabel("Objective above the best fit")
    ax.set_title("Real data: each point re-optimised from 8-24 starts (Ea prior removed)", fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / "fig2_ea_profile.png"); plt.close(fig)
    write_csv(OUT / "fig2_ea_profile.csv", [{"ea_fixed": e, "objective_above_best": d} for e, d in zip(eas, dev)])
    return {"best_objective": best, "upper_limit": upper, "points": dict(zip(eas, dev))}


def cliff(theta, kclim, f0, temp):
    gap = lambda ea: (M.fstar(temp, theta, kclim, 1000.0 * ea) if np.isfinite(M.fstar(temp, theta, kclim, 1000.0 * ea))
                      else 0.5) - f0
    return float(brentq(gap, 20, 150)) if gap(20) * gap(150) < 0 else None


def fig_takeoff(pf):
    p = pf["primary"]["params"]
    cases = [("Primary-fit kinetics, fitted maturity", np.exp(p["log_theta"]), np.exp(p["log_kclim"]),
              float(expit(p["f0:A3"])), 100.0, "right"),
             ("Prior-centre kinetics, assumed maturity", M.AC["theta25"], M.AC["kclim25"], 0.24, 112.0, "left")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    rows, cliffs = [], {}
    for ax, (title, th, kc, f0, ea_max, f0_label) in zip(axes, cases):
        ea = np.linspace(20, ea_max, 369)
        for temp, col in ((15.0, BLUE), (20.0, ORANGE), (25.0, AQUA)):
            fs = np.array([M.fstar(temp, th, kc, 1000.0 * e) for e in ea], float)
            ax.plot(ea, fs, color=col, lw=1.6)
            k = np.nanargmax(np.where(np.isfinite(fs), ea, np.nan))
            ax.text(ea[k] + 1, fs[k], f"{temp:.0f} °C", color=INK, fontsize=8, va="center")
            c = cliff(th, kc, f0, temp)
            cliffs[f"{title} | {temp:.0f} C"] = c
            if c is not None:
                ax.plot([c], [f0], "o", color=col, ms=5, mec=SURFACE, mew=0.8)
            rows += [{"case": title, "temp_c": temp, "ea": float(e), "fstar": float(v)} for e, v in zip(ea[::8], fs[::8])]
        ax.hlines(f0, 20, ea_max, color=INK2, lw=1, ls="--")
        if f0_label == "right":
            ax.text(ea_max + 1, f0 + 0.004, f"f0 = {f0:.3f}", color=INK2, fontsize=8, va="bottom")
        else:
            ax.text(21, f0 + 0.006, f"starting state f0 = {f0:.3f}", color=INK2, fontsize=8)
        ax.set_title(title, fontsize=9); ax.set_xlabel("Ea_clim (kJ mol⁻¹)")
        ax.set_xlim(20, ea_max + 14)
    axes[0].set_ylabel("Take-off threshold f*(T)")
    fig.text(0.5, -0.02, "A lot takes off at temperature T only while f0 is above f*(T); dots mark the Ea where a "
             "temperature stops taking off.", ha="center", color=INK2, fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "fig3_takeoff.png", bbox_inches="tight"); plt.close(fig)
    write_csv(OUT / "fig3_takeoff.csv", rows)
    return cliffs


def fig_recovery():
    rec = sorted(jsonl("recovery_criterion4.jsonl"), key=lambda r: (r["truth"], r["rep"]))
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    xs, labels = [], []
    for i, r in enumerate(rec):
        x = i + 2 * [35.0, 59.0, 90.0].index(r["truth"])
        hit = r["prof_lo"] <= r["truth"] <= r["prof_hi"]
        col = BLUE if hit else ORANGE
        ax.plot([x, x], [r["prof_lo"], r["prof_hi"]], color=col, lw=2.2, solid_capstyle="round")
        ax.plot([x], [r["ea_mode"]], "o", color=col, ms=5, mec=SURFACE, mew=0.8)
        ax.plot([x - 0.4, x + 0.4], [r["truth"]] * 2, color=INK, lw=1.2)
        xs.append(x); labels.append(f"{r['truth']:.0f}\nr{r['rep']}")
    ax.set_xticks(xs, labels, fontsize=7)
    ax.set_xlabel("True Ea_clim and replicate (the black bar marks the truth)")
    ax.set_ylabel("Estimate and 95 % profile interval")
    ax.plot([], [], color=BLUE, lw=2.2, label="interval contains the truth")
    ax.plot([], [], color=ORANGE, lw=2.2, label="interval misses the truth")
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    ax.set_title("Simulated recovery (criterion 4), stopped at 12 of 150 replicates; upper ends at 150 are the bound",
                 fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / "fig4_recovery.png"); plt.close(fig)
    write_csv(OUT / "fig4_recovery.csv", [{k: r[k] for k in ("truth", "rep", "ea_mode", "prof_lo", "prof_hi")} for r in rec])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pf = json.load(open(P6 / "primary_fit.json", encoding="utf-8"))
    ser = D.load_development()
    rows, recovery, fixed = parameter_table(pf)
    write_csv(OUT / "parameter_table.csv", rows)
    fig_fits(pf, ser)
    profile = fig_profile()
    cliffs = fig_takeoff(pf)
    fig_recovery()
    summary = {"note": __doc__, "parameters": rows, "fixed_terms": fixed, "recovery_criterion4": recovery,
               "real_ea_profile_multistart": profile, "takeoff_cliff_ea": cliffs,
               "objectives": {k: pf[k]["objective"] for k in ("primary", "e2_refit", "fallback", "per_series_f0",
                                                              "sensitivity_both")}}
    json.dump(summary, open(OUT / "parameter_table.json", "w", encoding="utf-8"), indent=1, default=float)
    print(json.dumps({"upper_limit": profile["upper_limit"], "cliffs": cliffs, "recovery": recovery}, indent=1))


if __name__ == "__main__":
    main()
