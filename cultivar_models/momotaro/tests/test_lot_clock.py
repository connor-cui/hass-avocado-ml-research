"""Lot-level timing random effect (Spec.time_re_level = "lot"). AI-written (Claude), 2026-12-13. Gate-free: y/z dropped."""
import sys
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from momotaro import fit as FT, data as D

ser = D.load_development()
for s in ser: s.pop("y"); s.pop("z")
groups = list(dict.fromkeys(s["f0_group"] for s in ser))

lot = FT.Spec(time_re_sd=0.3, time_re_level="lot"); per = FT.Spec(time_re_sd=0.3)
names_l, free_l, _ = FT.layout(ser, lot); names_p, free_p, _ = FT.layout(ser, per)
lt_l = [n for n in free_l if n.startswith("lt:")]
assert lt_l == [f"lt:lot:{g}" for g in groups], lt_l
print("1 one entry per f0 group:", len(lt_l), "vs", len([n for n in free_p if n.startswith("lt:")]), "per series")

from scipy.special import logit
from momotaro import model as M
base = {"log_theta": np.log(M.AC["theta25"]), "log_kclim": np.log(M.AC["kclim25"]), "ea": 59.0, "log_sigma": np.log(0.15)}
for n in free_p:
    if n.startswith("f0:"): base[n] = float(logit(0.3))
    if n.startswith("ls:"): base[n] = 0.0
rng = np.random.default_rng(1); val = {g: float(rng.normal(0, 0.3)) for g in groups}
pl = dict(base, **{f"lt:lot:{g}": val[g] for g in groups})
pp = dict(base, **{f"lt:{s['id']}": val[s["f0_group"]] for s in ser})
a = FT.predict_all(pl, ser, lot); b = FT.predict_all(pp, ser, per)
d = max(float(np.max(np.abs(a[s["id"]] - b[s["id"]]))) for s in ser)
assert d < 1e-12, d
print("2 shared lot clock = per-series clocks set equal within the lot (max diff %.1e)" % d)

for fn in (FT.re_logdet, FT.re_effective_df, FT.re_marginal):
    try:
        fn(pl, ser, lot); raise SystemExit(f"{fn.__name__} should refuse lot-level clocks")
    except NotImplementedError:
        pass
try:
    FT.profile_interval(ser, lot, "ea", res_free={"params": pl, "objective": 0.0}, laplace_re=True)
    raise SystemExit("profile_interval(laplace_re=True) should refuse lot-level clocks")
except NotImplementedError:
    pass
print("3 re_logdet, re_effective_df, re_marginal and profile_interval(laplace_re) refuse lot-level clocks")
s_nogroup = {k: v for k, v in ser[0].items() if k != "f0_group"}
assert np.array_equal(FT.warped_t({"lt:" + ser[0]["id"]: 0.1}, s_nogroup), ser[0]["t"] * np.exp(0.1))
print("3b warped_t needs no f0_group when the series has its own clock")
try:
    FT.layout(ser, FT.Spec(time_re_sd=0.3, time_re_level="batch")); raise SystemExit("bad level accepted")
except ValueError:
    print("4 unknown level rejected")
print("ALL OK")
