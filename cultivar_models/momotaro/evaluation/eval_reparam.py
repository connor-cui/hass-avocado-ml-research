import sys, json
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM); sys.path.insert(0, ARM + r"\evaluation")
import momotaro, numpy as np
from eval_design import blind_design, fisher, FT
R = 8.314462618
def transform(I, th, Tref_c):
    # new coords: log kclim at Tref replaces log kclim25; d logk25 / d Ea = (1e3/R)(1/Tref - 1/298.15)
    A = np.eye(len(th)); ik, ie = th.index("log_kclim"), th.index("ea")
    A[ik, ie] = (1e3 / R) * (1 / (Tref_c + 273.15) - 1 / 298.15)
    return A.T @ I @ A
if __name__ == "__main__":
    ser = blind_design(); spec = FT.Spec(); out = []
    for ea, f0 in ((59, 0.24), (59, 0.35), (90, 0.35), (90, 0.5), (35, 0.24)):
        I, th, J, W = fisher(ser, spec, ea, f0, 0.15, False)
        for Tref in (25.0, 20.0, 17.5, 15.0):
            In = transform(I, th, Tref); C = np.linalg.inv(In); sd = np.sqrt(np.diag(C)); Rm = C / np.outer(sd, sd)
            ev = np.linalg.eigvalsh(In); ie = th.index("ea")
            out.append({"ea": ea, "f0": f0, "Tref": Tref, "cond": float(ev.max() / ev.min()),
                        "corr_ea_logkclim": float(Rm[ie, th.index("log_kclim")]), "corr_ea_logtheta": float(Rm[ie, th.index("log_theta")]),
                        "sd_ea": float(sd[ie])})
            print(out[-1])
    json.dump(out, open(ARM + r"\results\evaluation\reparam_reference_temperature.json", "w"), indent=1)
