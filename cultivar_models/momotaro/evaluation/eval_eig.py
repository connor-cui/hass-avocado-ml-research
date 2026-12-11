import sys, json
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM); sys.path.insert(0, ARM + r"\evaluation")
import momotaro, numpy as np
from scipy.special import logit
from eval_design import blind_design, fisher, FT, M
if __name__ == "__main__":
    ser = blind_design(); spec = FT.Spec(); res = []
    for ea, f0 in ((59, 0.24), (90, 0.35)):
        I, th, J, W = fisher(ser, spec, ea, f0, 0.15, False)
        # scale Ea to units of 10 kJ/mol so eigenvectors are comparable
        Sc = np.diag([10.0 if n == "ea" else 1.0 for n in th]); Is = Sc @ I @ Sc
        ev, V = np.linalg.eigh(Is)
        rows = []
        for k in range(len(ev)):
            v = V[:, k]; big = {th[i]: round(float(v[i]), 2) for i in np.argsort(-np.abs(v))[:4]}
            rows.append({"eig": float(ev[k]), "sd_along": float(1 / np.sqrt(ev[k])), "top": big})
            print(ea, f0, "%.2e" % ev[k], "sd %.3g" % (1 / np.sqrt(ev[k])), big)
        # sensitivity of threshold gaps to each parameter: identifiable combos?
        def gaps(p):
            th_, kc = np.exp(p[0]), np.exp(p[1]); e = p[2]
            return [M.fstar(T, th_, kc, e * 1e3) for T in (15.0, 20.0)]
        res.append({"ea": ea, "f0": f0, "eigen": rows})
    json.dump(res, open(ARM + r"\results\evaluation\fisher_eigen.json", "w"), indent=1)
