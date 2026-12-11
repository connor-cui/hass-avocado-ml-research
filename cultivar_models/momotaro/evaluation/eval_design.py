"""Gate-free evaluation (no Momotaro y-values used): design identifiability and prior predictive checks.
Design = development time points, temperatures, weights and sd_dig only; y/z are discarded on load."""
import sys, json, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro, numpy as np
from scipy.special import logit, expit
from momotaro import model as M, fit as FT, data as D
OUT = ARM + r"\results\evaluation"

def blind_design():
    ser = D.load_development()
    for s in ser:
        s.pop("y"); s.pop("z")
    return ser

def point(series, spec, ea, f0, sigma=0.15):
    names, free, fixed = FT.layout(series, spec)
    p = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": ea,
         "log_sigma": np.log(sigma)}
    for n in free:
        if n.startswith("f0:"): p[n] = float(logit(f0))
        if n.startswith("ls:"): p[n] = 0.0
    return p, free

def zhat(p, series, spec):
    pr = FT.predict_all(p, series, spec)
    return np.concatenate([np.log(np.clip(pr[s["id"]], 0, None) + D.C_LOG) for s in series])

def fisher(series, spec, ea, f0, sigma=0.15, with_prior=True):
    p, free = point(series, spec, ea, f0, sigma)
    th = [n for n in free if n != "log_sigma"]
    base = zhat(p, series, spec)
    J = np.zeros((base.size, len(th)))
    for k, n in enumerate(th):
        h = 1e-4 if n != "ea" else 0.05
        q1, q2 = dict(p), dict(p); q1[n] += h; q2[n] -= h
        J[:, k] = (zhat(q1, series, spec) - zhat(q2, series, spec)) / (2 * h)
    W = np.concatenate([s["v"] * s["w"] / (sigma ** 2 + s["sd_dig"] ** 2) for s in series])
    I = J.T @ (W[:, None] * J)
    if with_prior:
        for k, n in enumerate(th):
            if n in ("log_theta", "log_kclim"): I[k, k] += 1.0
            if n == "ea": I[k, k] += 1 / 20.0 ** 2
            if n.startswith("ls:"): I[k, k] += 1 / 0.6 ** 2
    return I, th, J, W

def summarise_I(I, th):
    ev = np.linalg.eigvalsh(I)
    try:
        C = np.linalg.inv(I); sd = np.sqrt(np.diag(C)); R = C / np.outer(sd, sd)
    except np.linalg.LinAlgError:
        sd = np.full(len(th), np.nan); R = np.full((len(th),) * 2, np.nan)
    return {"sd": dict(zip(th, sd.round(4).tolist())), "cond": float(ev.max() / max(ev.min(), 1e-300)),
            "min_eig": float(ev.min()),
            "corr_ea": dict(zip(th, np.asarray(R)[th.index("ea")].round(3).tolist())) if "ea" in th else None}

def takeoff(ea, f0, T, theta=None, kclim=None):
    fs = M.fstar(T, theta or M.AC["theta25"], kclim or M.AC["kclim25"], ea * 1e3)
    return bool(np.isfinite(fs) and f0 > fs), (float(fs) if np.isfinite(fs) else None)

if __name__ == "__main__":
    t0 = time.time(); spec = FT.Spec(); ser = blind_design(); res = {}
    res["design"] = {s["id"]: {"T": s["temp_c"], "n": len(s["t"]), "t_max": float(s["t"].max()), "v": s["v"],
                               "median_sd_dig": float(np.median(s["sd_dig"])), "quality": s["quality"]} for s in ser}
    # 1. take-off thresholds at the prior centre
    res["fstar_at_centre"] = {str(ea): {str(T): takeoff(ea, 0.24, T)[1] for T in (15.0, 20.0, 25.0)}
                              for ea in (20, 35, 45, 59, 70, 80, 90, 105, 120, 150)}
    # 2. Fisher information scan
    scan = []
    for ea in (35, 45, 59, 70, 80, 90, 105, 120):
        for f0 in (0.15, 0.24, 0.35, 0.5):
            for sig in (0.15, 0.3):
                try:
                    I, th, J, W = fisher(ser, spec, ea, f0, sig, True); a = summarise_I(I, th)
                    I0, *_ = fisher(ser, spec, ea, f0, sig, False); b = summarise_I(I0, th)
                    to = {str(T): takeoff(ea, f0, T)[0] for T in (15.0, 20.0, 25.0)}
                    scan.append({"ea": ea, "f0": f0, "sigma": sig, "takeoff": to, "sd_ea_post": a["sd"]["ea"],
                                 "sd_ea_lik_only": b["sd"]["ea"], "cond_lik_only": b["cond"],
                                 "corr_ea": a["corr_ea"], "sd_all": a["sd"]})
                except Exception as e:
                    scan.append({"ea": ea, "f0": f0, "sigma": sig, "error": repr(e)})
        print("scan ea", ea, round(time.time() - t0), flush=True)
    res["fisher_scan"] = scan
    # 3. per-series Ea information share at the centre (Ea 59, f0 0.24, sigma 0.15)
    I, th, J, W = fisher(ser, spec, 59.0, 0.24, 0.15, False)
    k = th.index("ea"); off = 0; share = {}
    for s in ser:
        n = len(s["t"]); share[s["id"]] = float(np.sum(W[off:off + n] * J[off:off + n, k] ** 2)); off += n
    tot = sum(share.values()); res["ea_info_share_raw"] = {a: b / tot for a, b in share.items()}
    # 4. prior predictive (4000 draws): take-off probability per temperature; two f0 priors
    rng = np.random.default_rng(20261210); N = 4000
    lt = np.log(M.AC["theta25"]) + rng.normal(0, 1, N); lk = np.log(M.AC["kclim25"]) + rng.normal(0, 1, N)
    ea = np.clip(rng.normal(59, 20, N), 20, 150)
    f0_logit_flat = expit(rng.uniform(FT.F0_BOUNDS[0], FT.F0_BOUNDS[1], N)); f0_u = rng.uniform(0.05, 0.5, N)
    pp = {}
    for name, f0s in (("f0_flat_on_logit_bounds", f0_logit_flat), ("f0_uniform_0.05_0.5", f0_u)):
        out = {}
        for T in (15.0, 20.0, 25.0):
            ok = []; nostar = 0
            for i in range(N):
                fs = M.fstar(T, np.exp(lt[i]), np.exp(lk[i]), ea[i] * 1e3)
                if not np.isfinite(fs): nostar += 1; ok.append(False)
                else: ok.append(f0s[i] > fs)
            ok = np.array(ok)
            out[str(T)] = {"p_takeoff": float(ok.mean()), "p_no_threshold": nostar / N}
        allT = np.ones(N, bool)
        for T in (15.0, 20.0, 25.0):
            allT &= np.array([np.isfinite(M.fstar(T, np.exp(lt[i]), np.exp(lk[i]), ea[i] * 1e3)) and
                              f0s[i] > M.fstar(T, np.exp(lt[i]), np.exp(lk[i]), ea[i] * 1e3) for i in range(N)])
        out["p_takeoff_all_three"] = float(allT.mean()); pp[name] = out
    res["prior_predictive_takeoff"] = pp
    # 5. lag-time sensitivity to f0 near the threshold (centre, 20 C): illustrates the kink
    lag = []
    fs20 = takeoff(59.0, 0.24, 20.0)[1]
    tt = np.linspace(0, 40, 801)
    for gap in (0.0005, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1):
        y = M.efflux(tt, M.AC["theta25"], M.AC["kclim25"], 59e3, fs20 + gap, 20.0)
        i = np.argmax(y >= 0.1 * y.max()) if y.max() > 0 else -1
        lag.append({"gap_f0_minus_fstar": gap, "t10pct_d": float(tt[i]) if i >= 0 else None, "peak": float(y.max())})
    res["lag_vs_gap_20C_ea59"] = {"fstar": fs20, "rows": lag}
    res["runtime_s"] = round(time.time() - t0, 1)
    json.dump(res, open(OUT + r"\design_identifiability.json", "w"), indent=1, default=float)
    print("done", res["runtime_s"])
