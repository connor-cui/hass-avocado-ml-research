import sys, json
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from momotaro import model as M
OUT = ARM + r"\results\evaluation"
r = json.load(open(OUT + r"\design_identifiability.json"))
fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
# (a) take-off threshold vs Ea
eas = np.linspace(20, 150, 261)
for T, c in ((15.0, "#2b6cb0"), (20.0, "#c05621"), (25.0, "#2f855a")):
    fs = [M.fstar(T, M.AC["theta25"], M.AC["kclim25"], e * 1e3) for e in eas]
    ax[0].plot(eas, fs, color=c, label=f"{T:.0f} C")
ax[0].axhline(0.24, ls="--", color="grey", lw=1); ax[0].text(22, 0.25, "start value f0 = 0.24", fontsize=8, color="grey")
ax[0].set_xlabel("Ea_clim (kJ/mol)"); ax[0].set_ylabel("take-off threshold f*(T)")
ax[0].set_title("(a) Threshold rises with Ea; no take-off at 15 C above ~85", fontsize=9); ax[0].legend(fontsize=8)
# (b) Fisher SD of Ea vs true Ea
sc = [x for x in r["fisher_scan"] if "error" not in x and x["sigma"] == 0.15]
for f0, c in ((0.15, "#a0aec0"), (0.24, "#2b6cb0"), (0.35, "#c05621"), (0.5, "#2f855a")):
    xs = [x for x in sc if x["f0"] == f0]
    ax[1].plot([x["ea"] for x in xs], [min(x["sd_ea_lik_only"], 60) for x in xs], "o-", color=c, label=f"f0 {f0}")
ax[1].axhline(20, ls=":", color="k", lw=1); ax[1].text(36, 21, "prior SD 20", fontsize=8)
ax[1].set_ylim(0, 62); ax[1].set_xlabel("true Ea_clim (kJ/mol)"); ax[1].set_ylabel("Ea SD from data alone (capped at 60)")
ax[1].set_title("(b) Design information on Ea (sigma 0.15, synthetic)", fontsize=9); ax[1].legend(fontsize=8)
# (c) lag vs gap
rows = r["lag_vs_gap_20C_ea59"]["rows"]
ax[2].semilogx([x["gap_f0_minus_fstar"] for x in rows], [x["t10pct_d"] for x in rows], "o-", color="#6b46c1")
ax[2].set_xlabel("f0 - f*(20 C) (log scale)"); ax[2].set_ylabel("days to 10 % of peak")
ax[2].set_title("(c) Onset time diverges at the threshold; peak height unchanged", fontsize=9)
plt.tight_layout(); plt.savefig(OUT + r"\fig_design_identifiability.png", dpi=150)
print("ok")
