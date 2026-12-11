"""Synthetic recovery at the REAL development design (times, temperatures, weights, sd_dig) with parameters at the
prior centre (Ailsa Craig theta, kclim; f0 0.24 every group; lab scale 1; sigma 0.15). No Momotaro y-values."""
import sys, json, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro, numpy as np
from scipy.special import logit
from momotaro import model as M, fit as FT, data as D, recovery as RC
OUT = ARM + r"\results\evaluation"
if __name__ == "__main__":
    ser = D.load_development()
    for s in ser:
        s["y"] = None; s["z"] = None
    spec = FT.Spec(); names, free, fixed = FT.layout(ser, spec)
    params = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": 59.0,
              "log_sigma": np.log(0.15)}
    for n in free:
        if n.startswith("f0:"): params[n] = float(logit(0.24))
        if n.startswith("ls:"): params[n] = 0.0
    RC.N_COVER = 4
    out = OUT + r"\recovery_design_prior_centre.jsonl"
    open(out, "w").close()
    t = time.time()
    rows, summ = RC.run(ser, params, spec, workers=10, n_rep=12, out_jsonl=out)
    summ["note"] = "n_rep 12 per truth, profiles for first 4 (protocol: 50 and 20); parameters at prior centre, not a Momotaro fit"
    summ["runtime_s"] = round(time.time() - t, 1)
    json.dump(summ, open(OUT + r"\recovery_design_prior_centre_summary.json", "w"), indent=1, default=float)
    print(summ)
