"""Action item 5 (exploratory, synthetic only; never replaces criterion 4): recovery when each series also has a
random log time-scale (between-fruit timing variability), which the frozen simulator and the Fisher SD ignore.
Truth Ea 59 at the prior centre on the real design; s = 0 (control), 0.1, 0.2; 12 replicates each; 4 starts;
profile interval for every replicate.

Resumable (12-11): rows are appended to timing_noise_recovery.jsonl and finished (s, rep) pairs are skipped, because
the first run (6 workers) died with "paging file too small" after the 12 control rows. Seeds depend only on (s, rep),
so a resumed row is identical to the row an uninterrupted run would have written.
Usage: python -I eval_timing_noise.py [workers] [s values...]   then   python -I eval_timing_noise.py summary"""
import sys, os, json, copy
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro, numpy as np
from scipy.special import logit
from concurrent.futures import ProcessPoolExecutor
from momotaro import model as M, fit as FT, data as D
OUT = ARM + r"\results\evaluation"
ROWS = OUT + r"\timing_noise_recovery.jsonl"
S_ALL = (0.0, 0.1, 0.2)
def job(args):
    ser0, params, spec, s_time, rep = args
    rng = np.random.default_rng([20261212, int(s_time * 100), rep])
    ser = copy.deepcopy(ser0); sig = np.exp(params["log_sigma"])
    for s in ser:
        eps = rng.normal(0, s_time) if s_time > 0 else 0.0
        t_true = s["t"] * np.exp(eps)                      # this fruit's clock runs faster/slower
        tmp = dict(s); tmp["t"] = t_true
        y = FT.predict_series(params, tmp, spec)
        s["z"] = np.log(np.clip(y, 0, None) + D.C_LOG) + rng.normal(0, np.sqrt(sig ** 2 + s["sd_dig"] ** 2))
        s["y"] = np.exp(s["z"]) - D.C_LOG
    row = {"s_time": s_time, "rep": rep}
    try:
        r = FT.fit(ser, spec, n_starts=4, seed=7000 + rep, centre=dict(params))
        lo, hi, xhat, clo, chi = FT.profile_interval(ser, spec, "ea")
        row.update(ea=float(r["params"]["ea"]), success=bool(r["success"]), lo=float(lo), hi=float(hi),
                   covers=bool(lo <= 59.0 <= hi), cut_hi=bool(chi), sigma_hat=float(np.exp(r["params"]["log_sigma"])))
    except Exception as e:
        row.update(error=repr(e))
    return row
def load_rows():
    if not os.path.exists(ROWS): return []
    return [json.loads(l) for l in open(ROWS) if l.strip()]
def summarise():
    rows = load_rows(); summ = {}
    for s in S_ALL:
        rs = [r for r in rows if r["s_time"] == s and "ea" in r]
        if not rs: continue
        e = np.array([r["ea"] for r in rs])
        summ[str(s)] = {"n": len(rs), "failures": sum(not r["success"] for r in rs),
                        "errors": sum(1 for r in rows if r["s_time"] == s and "error" in r),
                        "median_ea": float(np.median(e)), "median_ratio": float(np.median(e) / 59.0),
                        "sd_ea": float(e.std(ddof=1)), "rmse": float(np.sqrt(np.mean((e - 59) ** 2))),
                        "coverage": int(sum(r["covers"] for r in rs)),
                        "median_width": float(np.median([r["hi"] - r["lo"] for r in rs])),
                        "median_sigma_hat": float(np.median([r["sigma_hat"] for r in rs]))}
    json.dump({"design": "real development design, prior centre, truth Ea 59, sigma 0.15, 4 starts, 12 reps per s",
               "summary": summ}, open(OUT + r"\timing_noise_recovery_summary.json", "w"), indent=1)
    print(json.dumps(summ, indent=1))
if __name__ == "__main__":
    if sys.argv[1:2] == ["summary"]:
        summarise(); sys.exit()
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    s_vals = [float(a) for a in sys.argv[2:]] or list(S_ALL)
    ser0 = D.load_development()
    for s in ser0: s["y"] = None; s["z"] = None
    spec = FT.Spec(); names, free, fixed = FT.layout(ser0, spec)
    params = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": 59.0, "log_sigma": np.log(0.15)}
    for n in free:
        if n.startswith("f0:"): params[n] = float(logit(0.24))
        if n.startswith("ls:"): params[n] = 0.0
    done = {(r["s_time"], r["rep"]) for r in load_rows() if "ea" in r}
    jobs = [(ser0, params, spec, s, rep) for s in s_vals for rep in range(12) if (s, rep) not in done]
    print("jobs to run", len(jobs), flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for row in ex.map(job, jobs):
            with open(ROWS, "a") as fh: fh.write(json.dumps(row) + "\n")
            print(json.dumps(row), flush=True)
    summarise()
