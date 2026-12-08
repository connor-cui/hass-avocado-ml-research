# Pyro NUTS timing check (8 Dec 2026). AI-written (Claude).

Pyro 1.9.2 NUTS (`potential_fn` = minus `study3c.Model.logp`, centred form, `full_mass=True`, `max_tree_depth=10`,
target acceptance 0.8), one chain, on a fresh synthetic data set (`study3c.synthetic(tag 6, run 0)`; tag 6 is not a
dev or validation tag). Ran 20 warm-up + 10 sampling iterations in 328 s (10.9 s per iteration).

This was measured while two other jobs used about 16 cores (3c-D, Add-on T), so it is pessimistic, and early warm-up
is the expensive phase. It confirms Pyro runs on this Windows laptop with the existing PyTorch emulator. At about 1-11 s
per iteration, a 3,500-iteration chain takes 1-11 h, so Study 3c must use one chain per process and a reduced model
if 3c-D allows one.
