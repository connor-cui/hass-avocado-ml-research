import sys, time, json
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM + r"\tests"); sys.path.insert(0, ARM)
import momotaro, numpy as np
from test_fit_synthetic import make
from momotaro import model as M, fit as FT, recovery as RC, sampler as SM
if __name__ == "__main__":
    n_steps = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    truth = {"theta": M.AC["theta25"], "kclim": M.AC["kclim25"], "ea": 70.0,
             "f0": {"A3": 0.2, "A1-T1": 0.18, "A1-T2": 0.22, "A1-T3": 0.2, "A1-T4": 0.25, "A1-T5": 0.16}}
    series, p = make(truth, np.random.default_rng(1)); spec = FT.Spec()
    r = FT.fit(series, spec, n_starts=8, workers=4); params = r["params"]
    rng = np.random.default_rng(np.random.SeedSequence(RC.SEED).spawn(3)[2].spawn(RC.N_REP)[0])
    ser = RC.simulate(series, params, spec, 90.0, rng)
    rr = FT.fit(ser, spec, n_starts=4, seed=RC.SEED + 2000, centre=dict(params))
    t = time.time(); x = rr["x"]; FT.objective(x, ser, spec); print("one eval s", round(time.time() - t, 4))
    t = time.time()
    chain, lp, acc, free = SM.run(ser, spec, rr["x"], n_walkers=32, n_steps=n_steps, workers=4, progress=50)
    print("mcmc s", round(time.time() - t), "acc", acc.mean().round(3), "mode ea", rr["params"]["ea"])
    burn = n_steps // 2
    print(json.dumps(SM.summary(chain, free, burn)))
    np.save(r"D:\Connor's_Drive\Codex_Editing_downloads\momotaro\work\chain_t90r0.npy", chain)
