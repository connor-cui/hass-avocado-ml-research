"""Which extra data would pin down a HIGH Ea? (W3; research report design recommendation.) AI-written (Claude),
2026-12-13. Gate-free and synthetic: development y/z are discarded on load; fits nothing.

Expected (Fisher plus prior) SD of Ea at true Ea 75, 85, 90 and 100 kJ/mol (f0 0.24, prior centre), frozen model and
timing random effect tau 0.3, for the real design and for candidate additions: a 17.5 C lot (to day 25), a 15 C
window extended to day 40 and to day 60, a second 20 C lot, a 12 C series, and a 17.5 C lot plus the 15 C extension.
Each run also records which temperatures can take off (f0 > f*(T)). Added 12-13 after the first run showed no cold
arm takes off at Ea >= 85 when it has the A3 maturity: riper added lots (their own free f0 group, true f0 0.35 or
0.5) at 15 and 17.5 C, because the take-off threshold is a maturity threshold.
Caveat: Fisher information is local. Near the take-off kink it can mislead (a series that cannot take off carries
almost no local Ea information, yet its "no take-off" is information that Ea is above a value). The ranking of
designs is the useful output; absolute SDs at Ea >= 85 are not intervals. The next step for a chosen design is
simulated re-profiling (expected profile on noise-free data), which needs fits.
Also (12-13, after review): lot replication and split-lot designs with one clock per series or per lot, all
regenerated here (keys rows, replication_rows, lot_level_rows; windows in WINDOW).
Output: results/evaluation/design_high_ea.json.  Usage: python -I evaluation/eval_design_highea.py
"""
import sys, json, copy
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM); sys.path.insert(0, ARM + r"\evaluation")
import momotaro  # noqa: F401
import numpy as np
import eval_design_re as DR

DESIGNS = {
    "as_is": lambda s: s,
    "+17.5C_lot": lambda s: DR.add_series(s, "X-17C", 17.5, 25.0),
    "15C_to_d40": lambda s: DR.extend_15(s, 40.0),
    "15C_to_d60": lambda s: DR.extend_15(s, 60.0),
    "+20C_lot": lambda s: DR.add_series(s, "X-20C-b", 20.0, 14.0),
    "+12C": lambda s: DR.add_series(s, "X-12C", 12.0, 40.0),
    "+17.5C_and_15C_to_d40": lambda s: DR.add_series(DR.extend_15(s, 40.0), "X-17C", 17.5, 25.0),
}


def riper(ser, sid, T, t_max, f0):
    out = DR.add_series(ser, sid, T, t_max)
    out[-1]["f0_group"] = "X_" + sid; out[-1]["experiment"] = "X"; out[-1]["f0_true"] = f0
    return out


RIPER = {
    "+15C_riper_f0.35": lambda s: riper(s, "R15", 15.0, 25.0, 0.35),
    "+15C_riper_f0.50": lambda s: riper(s, "R15", 15.0, 25.0, 0.50),
    "+17.5C_riper_f0.35": lambda s: riper(s, "R17", 17.5, 25.0, 0.35),
    "+15C_and_17.5C_riper_f0.35": lambda s: riper(riper(s, "R15", 15.0, 25.0, 0.35), "R17", 17.5, 25.0, 0.35),
}


WINDOW = {15.0: 25.0, 17.5: 25.0, 20.0: 14.0, 25.0: 10.0}   # sampling window (days, daily points) of added series


def split_lot(ser, name, temps, f0):
    """One added harvest lot split across `temps`: its own free f0 group (true value f0), windows from WINDOW."""
    for T in temps:
        ser = DR.add_series(ser, f"{name}-{T}", T, WINDOW[T])
        ser[-1]["f0_group"] = name; ser[-1]["experiment"] = "X"; ser[-1]["f0_true"] = f0
    return ser


def lots(ser, T, n, f0=None, tag="L"):
    for k in range(n):
        sid = f"{tag}{T}_{k}"
        ser = riper(ser, sid, T, WINDOW[T], f0) if f0 else DR.add_series(ser, sid, T, WINDOW[T])
    return ser


def split3(temps, f0):
    return lambda s: split_lot(split_lot(split_lot(s, "S1", temps, f0), "S2", temps, f0), "S3", temps, f0)


REPLICATION = {
    "3x20C_lots": lambda s: lots(s, 20.0, 3),
    "3x17.5C_riper0.35": lambda s: lots(s, 17.5, 3, 0.35),
    "3x20C+3x17.5C_riper": lambda s: lots(lots(s, 20.0, 3), 17.5, 3, 0.35),
    "3x25C+3x20C+3x17.5C_riper": lambda s: lots(lots(lots(s, 25.0, 3), 20.0, 3), 17.5, 3, 0.35),
}
SPLIT = {
    "as_is": lambda s: s,
    "+1 split lot 17.5/20/25 f0 0.35": lambda s: split_lot(s, "S1", (17.5, 20.0, 25.0), 0.35),
    "+3 split lots 17.5/20/25 f0 0.35": split3((17.5, 20.0, 25.0), 0.35),
    "+3 split lots 15/20/25 f0 0.24": split3((15.0, 20.0, 25.0), 0.24),
    "+3 split lots 17.5/20/25 f0 0.24": split3((17.5, 20.0, 25.0), 0.24),
    "+3 split lots 15/20/25 f0 0.35": split3((15.0, 20.0, 25.0), 0.35),
}


def fisher_groups(series, tau, ea, f0, sigma=0.15, level="series"):
    """DR.fisher with per-group true f0 (added series carry f0_true); same priors and weights."""
    from scipy.special import logit
    from momotaro import model as M, fit as FT, data as D
    spec = FT.Spec(time_re_sd=(tau if tau > 0 else None), time_re_level=level)
    names, free, fixed = FT.layout(series, spec)
    p = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": ea, "log_sigma": np.log(sigma)}
    f0g = {s["f0_group"]: s.get("f0_true", f0) for s in series}
    for n in free:
        if n.startswith("f0:"): p[n] = float(logit(f0g.get(n[3:], f0)))
        if n.startswith("ls:") or n.startswith("lt:"): p[n] = 0.0
    th = [n for n in free if n != "log_sigma"]

    def z(q):
        pr = FT.predict_all(q, series, spec)
        return np.concatenate([np.log(np.clip(pr[s["id"]], 0, None) + D.C_LOG) for s in series])
    J = np.zeros((sum(len(s["t"]) for s in series), len(th)))
    for k, n in enumerate(th):
        h = 0.05 if n == "ea" else 1e-4
        q1, q2 = dict(p), dict(p); q1[n] += h; q2[n] -= h
        J[:, k] = (z(q1) - z(q2)) / (2 * h)
    W = np.concatenate([s["v"] * s["w"] / (sigma ** 2 + s["sd_dig"] ** 2) for s in series])
    I = J.T @ (W[:, None] * J)
    for k, n in enumerate(th):
        if n in ("log_theta", "log_kclim"): I[k, k] += 1.0
        if n == "ea": I[k, k] += 1 / 20.0 ** 2
        if n.startswith("ls:"): I[k, k] += 1 / 0.6 ** 2
        if n.startswith("lt:"): I[k, k] += 1 / tau ** 2
    C = np.linalg.inv(I); i = th.index("ea")
    to = {s["id"]: bool(np.isfinite(fs := M.fstar(s["temp_c"], M.AC["theta25"], M.AC["kclim25"], ea * 1e3))
                       and f0g[s["f0_group"]] > fs) for s in series if s["id"].startswith(("A3", "X", "R"))}
    return float(np.sqrt(C[i, i])), to


def main():
    ser0 = DR.blind(); res = {"note": __doc__, "rows": []}
    for ea in (75.0, 85.0, 90.0, 100.0):
        for dname, fn in DESIGNS.items():
            ser = fn(copy.deepcopy(ser0))
            for tau in (0.0, 0.3):
                try:
                    sd, share, to = DR.fisher(ser, tau, ea, 0.24)
                except Exception as e:
                    res["rows"].append({"ea": ea, "design": dname, "tau": tau, "error": repr(e)}); continue
                res["rows"].append({"ea": ea, "design": dname, "tau": tau, "sd_ea": sd, "ea_info_share": share,
                                    "takeoff": to})
                print(ea, dname, tau, round(sd, 2), to, flush=True)
    for ea in (75.0, 85.0, 90.0, 100.0):
        for dname, fn in RIPER.items():
            ser = fn(copy.deepcopy(ser0))
            for tau in (0.0, 0.3):
                try:
                    sd, to = fisher_groups(ser, tau, ea, 0.24)
                except Exception as e:
                    res["rows"].append({"ea": ea, "design": dname, "tau": tau, "error": repr(e)}); continue
                res["rows"].append({"ea": ea, "design": dname, "tau": tau, "sd_ea": sd, "takeoff_by_series": to})
                print(ea, dname, tau, round(sd, 2), to, flush=True)
    res["replication_rows"] = {}
    for ea in (75.0, 90.0):
        for dname, fn in REPLICATION.items():
            for tau in (0.0, 0.3):
                sd, _ = fisher_groups(fn(copy.deepcopy(ser0)), tau, ea, 0.24)
                res["replication_rows"][f"{ea}|{dname}|{tau}"] = sd
                print(ea, dname, tau, round(sd, 2), flush=True)
    res["lot_level_note"] = ("Fisher SD of Ea: frozen (tau 0), per-series clocks (tau 0.3 series), one clock per "
                             "harvest lot (tau 0.3 lot); added lots split across temperatures with their own free f0; "
                             f"windows (days, daily points) {WINDOW}; synthetic, local")
    res["lot_level_rows"] = {}
    for ea in (59.0, 75.0, 90.0):
        for dname, fn in SPLIT.items():
            row = {}
            for tau, lvl in ((0.0, "series"), (0.3, "series"), (0.3, "lot")):
                row[f"tau{tau}_{lvl}"] = fisher_groups(fn(copy.deepcopy(ser0)), tau, ea, 0.24, level=lvl)[0]
            res["lot_level_rows"][f"{ea}|{dname}"] = row
            print(ea, dname, {k: round(v, 2) for k, v in row.items()}, flush=True)
    json.dump(res, open(ARM + r"\results\evaluation\design_high_ea.json", "w"), indent=1)


if __name__ == "__main__":
    main()
