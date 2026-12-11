"""Action item 2 (exploratory method check, synthetic only): are 8 (fit) / 4 (recovery) starts enough?
For synthetic datasets at the real design (prior-centre parameters; truths 59 and 90), run 160 Latin-hypercube
starts, record each local optimum (objective, Ea, take-off pattern at 15/20/25 C for the A3 f0)."""
import sys, json, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro, numpy as np
from scipy.special import logit, expit
from scipy.stats import qmc
from concurrent.futures import ProcessPoolExecutor
from momotaro import model as M, fit as FT, data as D, recovery as RC
OUT = ARM + r"\results\evaluation"
def one(args):
    x0, ser, spec = args
    try:
        r = FT.optimise_one(x0, ser, spec); return r["x"], float(r["fun"])
    except Exception as e:
        return None, float("inf")
if __name__ == "__main__":
    ser0 = D.load_development()
    for s in ser0: s["y"] = None; s["z"] = None
    spec = FT.Spec(); names, free, fixed = FT.layout(ser0, spec)
    params = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": 59.0, "log_sigma": np.log(0.15)}
    for n in free:
        if n.startswith("f0:"): params[n] = float(logit(0.24))
        if n.startswith("ls:"): params[n] = 0.0
    lo = np.array([FT.bounds_for(n)[0] for n in free]); hi = np.array([FT.bounds_for(n)[1] for n in free])
    # LHS box: log theta/kclim within +-2 of AC, Ea 25-140, logit f0 within logit(0.05..0.6), ls +-1, log sigma log(0.05..1)
    box_lo, box_hi = [], []
    for n in free:
        if n in ("log_theta", "log_kclim"): c = params[n]; box_lo.append(c - 2); box_hi.append(c + 2)
        elif n == "ea": box_lo.append(25); box_hi.append(140)
        elif n.startswith("f0:"): box_lo.append(logit(0.05)); box_hi.append(logit(0.6))
        elif n.startswith("ls:"): box_lo.append(-1); box_hi.append(1)
        else: box_lo.append(np.log(0.05)); box_hi.append(np.log(1.0))
    N = 160; res = []
    for ti, truth in ((1, 59.0), (2, 90.0)):
        for rep in range(3):
            rng = np.random.default_rng(np.random.SeedSequence(RC.SEED).spawn(3)[ti].spawn(RC.N_REP)[rep])
            ser = RC.simulate(ser0, params, spec, truth, rng)
            X = qmc.scale(qmc.LatinHypercube(d=len(free), seed=100 * ti + rep).random(N), box_lo, box_hi)
            t = time.time()
            with ProcessPoolExecutor(6) as ex:
                outs = list(ex.map(one, [(x, ser, spec) for x in X]))
            vals = np.array([o[1] for o in outs]); best = vals.min()
            rows = []
            for (x, f), x0 in zip(outs, X):
                if x is None: rows.append({"f": None}); continue
                p = FT.unpack(x, ser, spec); f0 = float(expit(p["f0:A3"]))
                pat = "".join("Y" if (np.isfinite(fs := M.fstar(T, np.exp(p["log_theta"]), np.exp(p["log_kclim"]), p["ea"] * 1e3)) and f0 > fs) else "n" for T in (15.0, 20.0, 25.0))
                rows.append({"f": f, "ea": float(p["ea"]), "pattern": pat, "ea_start": float(x0[free.index("ea")])})
            ok = np.isfinite(vals)
            hit = int(np.sum(vals - best < 0.01))
            first8 = float(np.min(vals[:8])); first4 = float(np.min(vals[:4]))
            pats = {}
            for r_ in rows:
                if r_.get("f") is not None: pats.setdefault(r_["pattern"], []).append(r_["f"])
            summ = {"truth": truth, "rep": rep, "n_starts": N, "n_failed": int((~ok).sum()), "best": float(best),
                    "ea_at_best": rows[int(vals.argmin())]["ea"], "hits_within_0.01": hit,
                    "gap_first8": first8 - best, "gap_first4": first4 - best,
                    "p_single_start_hits": hit / N,
                    "patterns": {k: {"n": len(v), "best_f": min(v)} for k, v in pats.items()},
                    "runtime_s": round(time.time() - t)}
            print(json.dumps(summ), flush=True); res.append({"summary": summ, "rows": rows})
    json.dump(res, open(OUT + r"\starts_study.json", "w"), indent=1, default=float)
