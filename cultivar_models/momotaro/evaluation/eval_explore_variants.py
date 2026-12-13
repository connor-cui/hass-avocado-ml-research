"""Exploratory variants of the primary development fit (post hoc, after the Phase 6 primary fit was seen; test plan in
`reports/Momotaro real fit misfit fixes.md`). AI-written (Claude), 2026-12-13. Never changes E1/E2, the primary
model or the external check; every result is a labelled sensitivity.

Variants (frozen model code untouched; changes are made in this process only, so each run uses one worker):
  phi0    Gwanpua 2018's own initial condition: internal ethylene starts from the small initial efflux phi0
          (c0_mode="phi0") instead of the quasi-steady-state value at f0. Targets the pre-burst misfit.
  drop01  case-deletion influence diagnostic: the six A3 points at days 0 and 1 (all read as zero) are left out.
          Shows how much those six points drive Ea; it is not a fit anyone should use (data are never chosen by
          their effect on the result).
  btail<b>  b_tail fixed at <b> (e.g. btail2): Eq. 1 uses (1 - f)^b, slowing the approach to f = 1 (tail).
  Variants combine with "+", e.g. phi0+btail2.
Usage: python -I evaluation/eval_explore_variants.py <variant>
Output: results/phase6/explore_variants.json (one entry per variant).
"""
import sys, os, json, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from momotaro import fit as FT, data as D
from model.ailsa_craig import simulate_ac as S

OUT = os.path.join(ARM, "results", "phase6", "explore_variants.json")


def force(**kw):
    single, multi = S.simulate_efflux, S.simulate_efflux_multi
    S.simulate_efflux = lambda *a, **k: single(*a, **{**k, **kw})
    S.simulate_efflux_multi = lambda *a, **k: multi(*a, **{**k, **kw})


def phase_split(p, ser, spec):
    pred = FT.predict_all(p, ser, spec)
    tot = {"pre_burst": 0.0, "rise": 0.0, "peak": 0.0, "tail": 0.0}
    for s in ser:
        y = s["y"]; yp = np.clip(pred[s["id"]], 0, None); w = s["v"] * s["w"]
        r = np.log(y + D.C_LOG) - np.log(yp + D.C_LOG); ip = int(np.argmax(y))
        for j in range(len(y)):
            k = "pre_burst" if j < ip and y[j] < 0.15 else ("peak" if abs(j - ip) <= 1 else ("rise" if j < ip else "tail"))
            tot[k] += float(w[j] * r[j] ** 2)
    T = sum(tot.values())
    return {k: v / T for k, v in tot.items()}, T


def main():
    v = sys.argv[1]
    done = json.load(open(OUT)) if os.path.exists(OUT) else {"note": __doc__, "rows": {}}
    if v in done["rows"]:
        return
    ser = D.load_development()
    forced = {}
    for part in v.split("+"):
        if part == "phi0":
            forced["c0_mode"] = "phi0"
        elif part.startswith("btail"):
            forced["b_tail"] = float(part[5:])
        elif part == "drop01":
            for s in ser:
                if s["experiment"] == "A3":
                    keep = s["t"] > 1.5
                    for k in ("t", "y", "z", "sd_dig", "w"):
                        s[k] = np.asarray(s[k])[keep]
        else:
            raise SystemExit(f"unknown variant {part}")
    if forced:
        force(**forced)
    spec = FT.Spec(); t0 = time.time()
    r = FT.fit(ser, spec, workers=1)
    p = r["params"]
    shares, sse = phase_split(p, ser, spec)
    lo, hi, xhat, clo, chi = FT.profile_interval(ser, spec, "ea")
    row = {"variant": v, "ea": p["ea"], "at_bound": [k for k, b in r["at_bound"].items() if b], "success": r["success"],
           "objective": r["objective"], "sigma": float(np.exp(p["log_sigma"])),
           "f0_A3": float(1 / (1 + np.exp(-p["f0:A3"]))), "phase_share": shares, "weighted_sse": sse,
           "profile_ea": {"lo": lo, "hi": hi, "prior_free_min": xhat, "cut_lo": clo, "cut_hi": chi},
           "params": p, "runtime_s": time.time() - t0}
    done = json.load(open(OUT)) if os.path.exists(OUT) else done
    done["rows"][v] = row
    json.dump(done, open(OUT, "w"), indent=1, default=float)
    print("variant", v, json.dumps({k: row[k] for k in ("ea", "at_bound", "sigma", "phase_share", "profile_ea")},
                                          default=float), flush=True)


if __name__ == "__main__":
    main()
