"""Convergence diagnostics for the 3000-step ensemble-MCMC test chain (test_sampler.py 3000; synthetic data,
truth Ea 90, the tests' synthetic design, not the real design). Reads the chain saved on D: and writes
results/evaluation/mcmc_test_chain_diagnostics.json. Exploratory method check only."""
import sys, json
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro, numpy as np
from momotaro import sampler as SM
CHAIN = r"D:\Connor's_Drive\Codex_Editing_downloads\momotaro\work\chain_t90r0.npy"
ch = np.load(CHAIN)                         # (steps, walkers, dims); dim index of Ea found from the saved summary
n, w, d = ch.shape
# Ea is the free parameter whose values sit in the 20-150 box and match the logged median; locate it robustly.
ea_i = int(np.argmin([abs(np.median(ch[n // 2:, :, j]) - 79.41) for j in range(d)]))
ea = ch[:, :, ea_i]
out = {"shape": [n, w, d], "ea_index": ea_i}
for lo, hi in ((1500, 2250), (2250, 3000), (1500, 3000)):
    s = ea[lo:hi].ravel()
    out[f"steps_{lo}_{hi}"] = {"median": float(np.median(s)), "q2.5": float(np.quantile(s, .025)),
                               "q97.5": float(np.quantile(s, .975)), "frac_above_85": float(np.mean(s > 85))}
tau = SM.autocorr_time(ea[1500:])
out["tau_post_burn"] = tau
out["n_over_tau"] = (n - 1500) / tau
out["approx_ess"] = w * (n - 1500) / tau
# split-R-hat across walker halves x time halves (Gelman et al. 2013), treating each walker as a chain
x = ea[1500:]; half = x.shape[0] // 2
chains = np.concatenate([x[:half].T, x[half:2 * half].T])      # (2w, half)
m, L = chains.shape
B = L * chains.mean(1).var(ddof=1); W = chains.var(1, ddof=1).mean()
out["split_rhat_walkers"] = float(np.sqrt(((L - 1) / L * W + B / L) / W))
out["walker_median_range"] = [float(np.min(np.median(x, 0))), float(np.max(np.median(x, 0)))]
out["verdict"] = ("not converged by the 50-tau rule (needs >= 50 tau post-burn steps)" if out["n_over_tau"] < 50
                  else "passes the 50-tau rule")
json.dump(out, open(ARM + r"\results\evaluation\mcmc_test_chain_diagnostics.json", "w"), indent=1)
print(json.dumps(out, indent=1))
