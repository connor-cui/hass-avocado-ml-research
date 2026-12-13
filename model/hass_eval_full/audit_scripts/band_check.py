"""Referee check (AI-written, Claude, 13 Dec 2026; post hoc, model-only): closed-form T* over independent truncated-normal Table 2 draws, five loop parameters and with Km_clim and fclim_0 added. Copied from the referee scratch run unchanged except this docstring."""
import numpy as np
R=8.314; Tref=283.0
rng=np.random.default_rng(1)
n=400000
def d(mu,sd): return np.maximum(rng.normal(mu,sd,n),0.05*mu)
V=d(0.49,0.08); kd=d(1.36,0.33); kc=d(0.35,0.05); Ed=d(19000,10000); Ec=d(59000,7800)
Km=d(0.016,0.007); r=np.clip(d(0.24,0.08),1e-6,1-1e-6)
def tstar(V,kd,kc,Ed,Ec,Km,r):
    a=V*kc*r*(1-r)/Km
    inv=np.log(kd/a)*R/(Ec-Ed)
    T=1/(1/Tref-inv)-273.15
    return T
def summ(T,label):
    T=T[np.isfinite(T)]
    q=np.quantile(T,[0.05,0.25,0.5,0.75,0.95])
    print(f"{label:38s} q05 {q[0]:6.1f} q25 {q[1]:6.1f} med {q[2]:5.1f} q75 {q[3]:5.1f} q95 {q[4]:6.1f}  P(T*>5) {np.mean(T>5):.2f}  P(0-12) {np.mean((T>0)&(T<12)):.2f}")
summ(tstar(V,kd,kc,Ed,Ec,0.016,0.24),"5 loop params (as abstract)")
summ(tstar(V,kd,kc,Ed,Ec,Km,0.24),"+ Km,clim")
summ(tstar(V,kd,kc,Ed,Ec,0.016,r),"+ fclim,0")
summ(tstar(V,kd,kc,Ed,Ec,Km,r),"+ Km,clim + fclim,0")
