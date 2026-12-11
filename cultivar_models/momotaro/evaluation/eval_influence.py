"""Linear influence of each series' timing on the Ea estimate (gate-free; development y/z discarded).
AI-written (Claude), 2026-12-11. Exploratory.

For the frozen model at a design point, a small change dz in the data moves the estimate by I^-1 J' W dz (I = Fisher
plus prior, J = Jacobian of the predicted log efflux). A timing perturbation of series i (clock t * exp(e_i)) gives
dz = dz/de_i * e_i, and dz/de_i is the Jacobian column of that series' lt parameter. The resulting dEa/de_i is the
linearised regression coefficient that analyse_timing_noise_drivers.py estimates from full refits, and its square times
var(e) is the Ea variance contributed by that series' timing.

Also reported: the conditional information share (J_ea^2 W, holding the other parameters fixed, as in eval_design.py)
next to a marginal share: the drop in 1/var(Ea) when the series is removed. These differ when f0 absorbs a series'
information, as happens near the take-off threshold.
Output: results/evaluation/influence_timing.json
"""
import sys, json
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from scipy.special import logit
from momotaro import model as M, fit as FT, data as D


def blind(drop=()):
    ser = D.load_development(drop=drop)
    for s in ser: s.pop("y"); s.pop("z")
    return ser


def jac(ser, spec, p, names):
    def z(q):
        pr = FT.predict_all(q, ser, spec)
        return np.concatenate([np.log(np.clip(pr[s["id"]], 0, None) + D.C_LOG) for s in ser])
    J = np.zeros((sum(len(s["t"]) for s in ser), len(names)))
    for k, n in enumerate(names):
        h = 0.05 if n == "ea" else 1e-4
        q1, q2 = dict(p), dict(p); q1[n] = q1.get(n, 0.0) + h; q2[n] = q2.get(n, 0.0) - h
        J[:, k] = (z(q1) - z(q2)) / (2 * h)
    return J


def analyse(ea, f0, sigma=0.15, drop=()):
    ser = blind(drop)
    spec0, spec1 = FT.Spec(), FT.Spec(time_re_sd=0.1)
    free0 = FT.layout(ser, spec0)[1]
    p = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": ea, "log_sigma": np.log(sigma)}
    for n in free0:
        if n.startswith("f0:"): p[n] = float(logit(f0))
        if n.startswith("ls:"): p[n] = 0.0
    th = [n for n in free0 if n != "log_sigma"]
    lts = [f"lt:{s['id']}" for s in ser]
    J = jac(ser, spec1, p, th + lts)
    Jt, Jl = J[:, :len(th)], J[:, len(th):]
    W = np.concatenate([s["v"] * s["w"] / (sigma ** 2 + s["sd_dig"] ** 2) for s in ser])
    I = Jt.T @ (W[:, None] * Jt)
    for k, n in enumerate(th):
        if n in ("log_theta", "log_kclim"): I[k, k] += 1.0
        if n == "ea": I[k, k] += 1 / 20.0 ** 2
        if n.startswith("ls:"): I[k, k] += 1 / 0.6 ** 2
    C = np.linalg.inv(I); i = th.index("ea")
    infl = (C @ Jt.T @ (W[:, None] * Jl))[i]               # dEa_hat / de_j
    off = np.cumsum([0] + [len(s["t"]) for s in ser])
    cond = {s["id"]: float(np.sum(W[off[j]:off[j + 1]] * Jt[off[j]:off[j + 1], i] ** 2)) for j, s in enumerate(ser)}
    tot = sum(cond.values())
    return ser, {"ea": ea, "f0": f0, "sd_ea": float(np.sqrt(C[i, i])),
                 "dEa_de": {s["id"]: float(v) for s, v in zip(ser, infl)},
                 "sd_ea_from_timing_s0.1": float(0.1 * np.sqrt(np.sum(infl ** 2))),
                 "conditional_share": {k: v / tot for k, v in cond.items()}}


if __name__ == "__main__":
    res = []
    for ea, f0 in ((59.0, 0.24), (45.0, 0.24), (59.0, 0.30), (35.0, 0.24)):
        ser, r = analyse(ea, f0)
        # marginal share: drop each A3 series and see how 1/var(Ea) falls
        prec = 1 / r["sd_ea"] ** 2; marg = {}
        for sid in ("A3-F2-15C", "A3-F2-20C", "A3-F2-25C"):
            _, r2 = analyse(ea, f0, drop=(sid,))
            marg[sid] = float((prec - 1 / r2["sd_ea"] ** 2) / prec)
        r["marginal_share_drop_one"] = marg
        res.append(r)
        print(ea, f0, "sd", round(r["sd_ea"], 2), "dEa/de", {k[3:]: round(v, 1) for k, v in r["dEa_de"].items()},
              "timing SD at s=0.1", round(r["sd_ea_from_timing_s0.1"], 1))
        print("   conditional share", {k[3:]: round(v, 3) for k, v in r["conditional_share"].items() if k.startswith("A3")},
              " marginal (drop-one)", {k[3:]: round(v, 3) for k, v in marg.items()})
    json.dump({"note": __doc__, "rows": res}, open(ARM + r"\results\evaluation\influence_timing.json", "w"), indent=1)
