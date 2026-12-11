"""Design identifiability with the per-series timing random effect (gate-free: development y/z are discarded on load).
AI-written (Claude), 2026-12-11. Exploratory.

Questions:
 (1) How much Ea precision does an honest timing random effect cost? Expected (Fisher plus prior) posterior SD of Ea
     for tau = 0 (frozen), 0.05, 0.1 and 0.2, at several points near the prior centre.
 (2) Which additional measurements would buy that precision back? The same SD after adding one hypothetical
     series, each with its own lt (when tau > 0) and the A3 f0 (same fruit lot):
     2nd 15 C lot; 15 C window extended to day 35; a 2nd 20 C lot; a 12 C series (to day 40); a 30 C series (to day 12);
     three extra 15 C lots. New series: daily points, series weight 1, point weight 1, sd_dig = median of A3 15 C.
     Existing weights are unchanged, so this is a what-if on information and not a reweighted protocol design.
Output: results/evaluation/design_identifiability_time_re.json
"""
import sys, json, copy
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from scipy.special import logit
from momotaro import model as M, fit as FT, data as D

OUT = ARM + r"\results\evaluation"


def blind():
    ser = D.load_development()
    for s in ser: s.pop("y"); s.pop("z")
    return ser


def add_series(ser, sid, T, t_max, step=1.0):
    base = next(s for s in ser if s["id"] == "A3-F2-15C")
    t = np.arange(0.0, t_max + 1e-9, step)
    new = {"id": sid, "experiment": "A3", "temp_c": T, "f0_group": "A3", "t": t, "quality": "B",
           "sd_dig": np.full(t.size, float(np.median(base["sd_dig"]))), "v": 1.0, "w": np.ones(t.size)}
    return ser + [new]


def extend_15(ser, t_max=35.0):
    out = copy.deepcopy(ser)
    s = next(s for s in out if s["id"] == "A3-F2-15C")
    extra = np.arange(np.floor(s["t"].max()) + 1.0, t_max + 1e-9, 1.0)
    s["t"] = np.r_[s["t"], extra]; s["sd_dig"] = np.r_[s["sd_dig"], np.full(extra.size, np.median(s["sd_dig"]))]
    s["w"] = np.r_[s["w"], np.ones(extra.size)]
    return out


DESIGNS = {
    "as_is": lambda s: s,
    "+15C_lot": lambda s: add_series(s, "X-15C-b", 15.0, 18.0),
    "15C_to_d35": lambda s: extend_15(s, 35.0),
    "+20C_lot": lambda s: add_series(s, "X-20C-b", 20.0, 14.0),
    "+12C": lambda s: add_series(s, "X-12C", 12.0, 40.0),
    "+30C": lambda s: add_series(s, "X-30C", 30.0, 12.0),
    "+3x15C_lots": lambda s: add_series(add_series(add_series(s, "X-15C-b", 15.0, 18.0), "X-15C-c", 15.0, 18.0), "X-15C-d", 15.0, 18.0),
}


def fisher(series, tau, ea, f0, sigma=0.15):
    spec = FT.Spec(time_re_sd=(tau if tau > 0 else None))
    names, free, fixed = FT.layout(series, spec)
    p = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": ea, "log_sigma": np.log(sigma)}
    for n in free:
        if n.startswith("f0:"): p[n] = float(logit(f0))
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
    C = np.linalg.inv(I)
    i = th.index("ea")
    sd = float(np.sqrt(C[i, i]))
    # information share per series for Ea, conditional on the others (diagonal contribution, as in eval_design)
    off = np.cumsum([0] + [len(s["t"]) for s in series])
    share = {s["id"]: float(np.sum(W[off[j]:off[j + 1]] * J[off[j]:off[j + 1], i] ** 2)) for j, s in enumerate(series)}
    tot = sum(share.values()) or 1.0
    takeoff = {str(T): bool(np.isfinite(fs := M.fstar(T, M.AC["theta25"], M.AC["kclim25"], ea * 1e3)) and f0 > fs)
               for T in sorted({s["temp_c"] for s in series})}
    return sd, {k: round(v / tot, 4) for k, v in share.items()}, takeoff


if __name__ == "__main__":
    ser0 = blind(); res = {"note": __doc__, "rows": []}
    for ea, f0 in ((59.0, 0.24), (45.0, 0.24), (70.0, 0.24), (59.0, 0.30)):
        for dname, fn in DESIGNS.items():
            ser = fn(copy.deepcopy(ser0))
            for tau in (0.0, 0.05, 0.1, 0.2):
                try:
                    sd, share, to = fisher(ser, tau, ea, f0)
                except Exception as e:
                    res["rows"].append({"ea": ea, "f0": f0, "design": dname, "tau": tau, "error": repr(e)}); continue
                res["rows"].append({"ea": ea, "f0": f0, "design": dname, "tau": tau, "sd_ea": sd,
                                    "ea_info_share": share, "takeoff": to})
                print(ea, f0, dname, tau, round(sd, 2), to, flush=True)
    json.dump(res, open(OUT + r"\design_identifiability_time_re.json", "w"), indent=1)
