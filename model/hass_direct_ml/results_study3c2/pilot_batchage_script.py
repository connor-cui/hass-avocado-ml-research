import time, numpy as np, torch
torch.set_num_threads(1)
import study3c2 as C, study3b as S3B
em = S3B.load_emulator()
obs, tr = C.synthetic_ba(0, em, exact=True, tag=8)          # tag 8: timing only
m = C.BatchAge(em, obs)
t = time.time(); inits, info = C.multistart_ba(m, seed=1); print("multistart", round(time.time() - t), "s", info, flush=True)
t = time.time(); r = C.run_chain(lambda q: -m.logp(q[None])[0], inits[0], 300, 100, seed=11); dt = time.time() - t
print("pyro 400 it", round(dt), "s ->", round(dt / 400, 3), "s/it; grad evals/it (sampling)", r["mean_grad_evals"], "maxdepth", r["frac_max_depth"],
      "ebfmi", round(r["ebfmi"], 2), "div", r["n_div"], "step", r["step_size"], "true sigma", round(tr["sig"], 3), "tau", round(tr["tau"], 3), flush=True)
