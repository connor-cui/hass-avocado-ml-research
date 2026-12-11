import sys, json
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM + r"\tests"); sys.path.insert(0, ARM)
import momotaro, numpy as np
from test_fit_synthetic import make
from momotaro import model as M, fit as FT, recovery as RC
from model.ailsa_craig import simulate_ac as S
if __name__ == "__main__":
    truth = {"theta": M.AC["theta25"], "kclim": M.AC["kclim25"], "ea": 70.0,
             "f0": {"A3": 0.2, "A1-T1": 0.18, "A1-T2": 0.22, "A1-T3": 0.2, "A1-T4": 0.25, "A1-T5": 0.16}}
    series, p = make(truth, np.random.default_rng(1)); spec = FT.Spec()
    r = FT.fit(series, spec, n_starts=8, workers=4); params = r["params"]
    out = []
    for rep in (0, 1):
        rng = np.random.default_rng(np.random.SeedSequence(RC.SEED).spawn(3)[2].spawn(RC.N_REP)[rep])
        ser = RC.simulate(series, params, spec, 90.0, rng)
        rr = FT.fit(ser, spec, n_starts=4, seed=RC.SEED + 2000 + rep, centre=dict(params))
        x = rr["x"]; free = rr["free"]; ie = free.index("ea")
        row = {"rep": rep, "ea": float(x[ie])}
        for rt, at in ((1e-8, 1e-12), (1e-10, 1e-14), (1e-11, 1e-15)):
            S.RTOL, S.ATOL = rt, at
            vals = []
            for d in (-0.02, -0.01, 0, 0.01, 0.02):
                xx = x.copy(); xx[ie] += d; vals.append(float(FT.objective(xx, ser, spec)))
            row[f"rtol{rt:g}"] = vals
        S.RTOL, S.ATOL = 1e-8, 1e-12
        out.append(row); print(row, flush=True)
    json.dump(out, open(ARM + r"\results\evaluation\solver_tolerance_check.json", "w"), indent=1)
