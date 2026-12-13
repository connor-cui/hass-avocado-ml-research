"""Figures for report sections 8b, 8c and 8d from saved synthetic results (no fits). AI-written (Claude), 2026-12-13.
Output: results/evaluation/fig_overnight_8b_8d.png"""
import sys, json
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

OUT = ARM + r"\results\evaluation"
COL = {15: "#2b6cb0", 20: "#c05621", 25: "#2f855a"}


def bias_by_tau(ax):
    rows = [json.loads(l) for l in open(OUT + r"\time_re_recovery.jsonl") if l.strip()]
    taus = {"re05": 0.05, "re10": 0.1, "re20": 0.2, "re30": 0.3}
    xs, ms, ses, ns = [], [], [], []
    for m, tau in taus.items():
        e = np.array([r["prof_min"] - 59.0 for r in rows if r["kind"] == "scale" and r["s"] == 0.1
                      and r["truth"] == 59.0 and r["model"] == m and "prof_min" in r])
        if e.size < 2: continue
        xs.append(tau); ms.append(e.mean()); ses.append(e.std(ddof=1) / np.sqrt(e.size)); ns.append(e.size)
        ax.plot(np.full(e.size, tau) + np.linspace(-0.006, 0.006, e.size), e, ".", color="#a0aec0", ms=5)
    ax.errorbar(xs, ms, yerr=1.96 * np.array(ses), fmt="o-", color="#2b6cb0", capsize=3, label="mean, 95 % CI")
    for x, m, n in zip(xs, ms, ns):
        ax.text(x + 0.008, m, f"n {n}", fontsize=7)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xlabel("timing random-effect SD tau"); ax.set_ylabel("prior-free Ea error (kJ/mol)")
    ax.set_title("(a) Upward Ea bias shrinks as tau grows\n(10 % rate spread, true Ea 59; suggestive)", fontsize=9)
    ax.legend(fontsize=8)


def newlot(ax):
    d = json.load(open(OUT + r"\newlot_peak.json"))["by_ea"]["59"]
    for T in (15, 20, 25):
        s = d["sensitivity_f0"][str(T)]
        off = np.array([float(k) for k in s]); pk = np.array([np.nan if v is None else v for v in s.values()], float)
        o = np.argsort(off)
        ax.plot(off[o], pk[o], "o-", color=COL[T], ms=3, label=f"{T} C")
        q = d["predictive"]["s0.3"][str(T)]
        lo, hi = q["quantiles_5_25_50_75_95"][0], q["quantiles_5_25_50_75_95"][4]
        x = 1.75 + 0.15 * (T - 15) / 5
        ax.plot([x, x], [lo, hi], color=COL[T], lw=2); ax.plot(x, q["quantiles_5_25_50_75_95"][2], "o", color=COL[T])
        ax.text(x, lo - 0.6, f"{100 * q['p_no_peak']:.0f} %", fontsize=7, color=COL[T], ha="center", va="top")
    ax.text(1.95, -2.6, "share with no peak", fontsize=6.5, ha="center")
    ax.text(-1.5, 22, "no take-off at offset -0.25 or below (15 C)\nor -0.75 or below (20 C)", fontsize=7, color=COL[15])
    ax.set_xlim(-1.6, 2.4); ax.set_ylim(-3.5, 34)
    ax.set_xlabel("lot maturity offset (logit f0)    |   new-lot 5-95 % range (SD 0.3)")
    ax.set_ylabel("peak day")
    ax.set_title("(b) A typical lot's 15 C peak sits at the take-off threshold\n(prior centre, Ea 59; parameter uncertainty excluded)", fontsize=9)
    ax.legend(fontsize=8, loc="upper center")


def design(ax):
    r = json.load(open(OUT + r"\design_high_ea.json"))["lot_level_rows"]
    eas = (59.0, 75.0, 90.0)
    styles = (("as_is", "tau0.0_series", "real design, frozen", "#4a5568", "-"),
              ("as_is", "tau0.3_series", "real design, clock per series", "#c05621", "-"),
              ("as_is", "tau0.3_lot", "real design, clock per lot", "#2b6cb0", "-"),
              ("+3 split lots 17.5/20/25 f0 0.35", "tau0.3_series", "+3 lots at 17.5/20/25 C, clock per series", "#c05621", "--"),
              ("+3 split lots 17.5/20/25 f0 0.35", "tau0.3_lot", "+3 lots at 17.5/20/25 C, clock per lot", "#2b6cb0", "--"))
    for dname, key, lab, c, ls in styles:
        ax.plot(eas, [r[f"{ea}|{dname}"][key] for ea in eas], "o", color=c, ls=ls, label=lab)
    ax.set_xlabel("true Ea (kJ/mol)"); ax.set_ylabel("expected SD of Ea (Fisher + prior)")
    ax.set_title("(c) Riper lots (f0 0.35) split across 17.5-25 C narrow Ea; with\nthem one clock per lot keeps most of the contrast (local, synthetic)", fontsize=9)
    ax.set_ylim(0, 12.5); ax.legend(fontsize=7)


def main():
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
    bias_by_tau(ax[0]); newlot(ax[1]); design(ax[2])
    plt.tight_layout(); plt.savefig(OUT + r"\fig_overnight_8b_8d.png", dpi=150)
    print("ok")


if __name__ == "__main__":
    main()
