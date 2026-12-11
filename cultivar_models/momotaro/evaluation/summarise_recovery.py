"""Recompute the recovery summary from the per-replicate rows, counting every replicate that has a profile
(the worker processes profiled all replicates; the parent's N_COVER patch did not reach them). Wilson 95 % CIs."""
import json, sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro")
import momotaro, numpy as np
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]
rows = [json.loads(l) for l in open(ARM + r"\results\evaluation\recovery_design_prior_centre.jsonl")]
out = {}
for ea in (35.0, 59.0, 90.0):
    rs = [r for r in rows if r["truth"] == ea]
    ok = [r for r in rs if r.get("success") and r.get("hessian_pd")]
    prof = [r for r in rs if "prof_lo" in r]
    cov = sum(bool(r.get("covers")) for r in prof)
    est = np.array([r["ea_mode"] for r in ok])
    width = np.array([r["prof_hi"] - r["prof_lo"] for r in prof])
    lap = np.array([r["laplace_sd"] for r in ok])
    out[str(ea)] = {"n": len(rs), "failed": len(rs) - len(ok), "failure_rate_wilson95": wilson(len(rs) - len(ok), len(rs)),
                    "bias_median_ratio": float(np.median(est / ea)), "rmse": float(np.sqrt(np.mean((est - ea) ** 2))),
                    "sd_estimates": float(est.std(ddof=1)), "coverage": f"{cov}/{len(prof)}", "coverage_wilson95": wilson(cov, len(prof)),
                    "median_profile_width": float(np.median(width)), "median_laplace_sd": float(np.median(lap)),
                    "profile_width_over_2x1.96_laplace": float(np.median(width) / (2 * 1.96 * np.median(lap))),
                    "one_sided_profiles": sum(bool(r.get("cut_lo") or r.get("cut_hi")) for r in prof),
                    "mean_upper_minus_lower_asymmetry": float(np.mean([(r["prof_hi"] - r["ea_mode"]) - (r["ea_mode"] - r["prof_lo"]) for r in prof]))}
out["note"] = ("12 replicates per truth at the real development design, parameters at the prior centre (Ea 59, f0 0.24, "
               "sigma 0.15); synthetic only. Protocol run is 50 replicates with profiles for 20; these counts are a preview.")
json.dump(out, open(ARM + r"\results\evaluation\recovery_design_prior_centre_summary_v2.json", "w"), indent=1)
print(json.dumps(out, indent=1))
