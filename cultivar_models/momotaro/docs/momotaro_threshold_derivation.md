# Take-off threshold of the Gwanpua f-C system: what it is and why it makes fitting hard

AI-written (Claude), 2026-12-10. Action item 4 of `reports/Ethylene model identifiability methods.md`.
Derived from the code that the model uses (`model/ailsa_craig/simulate_ac.py`: `ethylene_rhs`, `qss_c0`,
`take_off_threshold`), with the paper's settings (P = 0, b = 1, positive gas seed), then checked numerically.
No Momotaro data used.

## Equations

    df/dt = kclim * C/(Km + C) * f(1 - f)                (Eq. 1)
    dC/dt = Vmax * df/dt - kdiff * C                      (Eq. 2, P = 0)
    theta = kdiff * Km / Vmax

## Structure

1. **Every point with C = 0 is an equilibrium.** If there is no ethylene, f does not move. Below the threshold, f
   therefore **stays where it is**. It does not decay: numerically, f0 = f* - 0.02 at 20 C gives f = 0.1347 at
   day 0, 20 and 60. An earlier note in this arm said "f decays"; that was wrong and is corrected here.
2. **Stability of that line.** Near C = 0, dC/dt ~ C * (Vmax * kclim * f(1-f) / Km - kdiff). The line is unstable
   (ethylene grows) exactly where kclim * f(1 - f) > theta, which is the interval between the two roots
   f* = (1 - sqrt(1 - 4 theta/kclim))/2 and 1 - f*. So **f* is where the line of equilibria changes stability**
   (an exchange of stability along a line, not a hyperbolic saddle point). The climacteric carries f from f0 up to
   about 1 - f*, where it stops (f(60 d) = 0.850 against 1 - f* = 0.845 at 20 C, Ea 59).
3. **Where the threshold disappears.** f* exists only while 4 theta(T)/kclim(T) < 1. As Ea_clim rises, kclim(15 C)
   falls and the two roots f* and 1 - f* move together and merge at f = 1/2 (the "fold" of the stability boundary).
   Beyond that (about 85 kJ/mol at the Ailsa Craig theta and kclim), no f0 can take off at 15 C. Fruit starting at
   f0 > 1 - f* also never take off.
4. **Why onset time diverges.** With the QSS start, the initial ethylene C0 is itself proportional to the gap
   f0 - f*, and the growth rate of C is proportional to the gap too. So onset depends on the gap twice. Numerically
   (20 C, Ea 59, Ailsa Craig theta and kclim): peak at day 13.4 for gap 0.01, 26.4 for gap 0.001, beyond 60 for gap
   0.0001. That is roughly 13 days per decade at first, then faster, which is steeper than the pure
   logarithmic law ln(1/gap)/lambda with lambda = kclim * sqrt(1 - 4 theta/kclim) = 0.35 per day (6.6 days per
   decade). The research report's statement "log divergence through a saddle-node" is therefore only approximately
   right. The qualitative conclusion is unchanged: a change of f0 in the third or fourth decimal place moves onset by
   weeks.
5. **Peak height does not depend on the gap.** It is set by how far f travels (to about 1 - f*) and by the rates
   (6.96 uL/kg/h for every gap in the check above). So timing carries the temperature information, and the gap
   controls timing.

## Consequences for fitting (all seen in the synthetic dry runs)

- The objective in f0 or Ea has a wall on the side where the gap closes and a flat "no climacteric" plateau on the
  other side. That makes finite-difference gradients and Laplace Hessians unreliable at optima that sit near f*.
- Different patterns of which temperatures take off form separate basins, so multistart optimisation finds
  several optima.
- At high Ea the 15 C series sits on the plateau or the wall, so the Ea profile becomes one-sided.
- These are properties of the model and design. The frozen criterion 4 is meant to detect them. They are not
  code faults.
