"""Referee check (AI-written, Claude, 13 Dec 2026; post hoc, model-only): two-phase runs (28 d storage, then 20 C) with store ethylene 0, 0.01 and 0.1 uL/L, central parameters. Copied from the referee scratch run unchanged except this docstring."""
import math, sys
import numpy as np
from scipy.integrate import solve_ivp
sys.path.insert(0, r"D:/Connor's_Drive/Codex_Editing/model/Hass Avocado ML/step_2")
import mechanism as M
CP=(0.49,1.36,0.35,0.09,0.10); CE=(19000,59000,136000,275000)
def rates(TC):
    inv=1/M.REFERENCE_K-1/(TC+273.15)
    return tuple(k*math.exp(e*inv/M.GAS_CONSTANT) for k,e in zip(CP[1:],CE))
def cgas(ppm,TC): return ppm*1e-6*101325/(8.314*(TC+273.15))
DAYS=np.linspace(0.02,80,4000)
def two_phase(Ts,ds,ppm,Tr=20.0):
    r1=rates(Ts); y=list(M.initial_state(r1[0])); g0=y[0]
    if ds>0:
        s=solve_ivp(lambda t,s: M.rhs(s,cgas(ppm,Ts),CP[0],r1),(0,ds),y,method="LSODA",rtol=M.RTOL,atol=M.STATE_ATOL,max_step=0.5); y=s.y[:,-1]
    r2=rates(Tr)
    s2=solve_ivp(lambda t,s: M.rhs(s,cgas(ppm,Tr),CP[0],r2),(0,80),y,method="LSODA",t_eval=DAYS,rtol=M.RTOL,atol=M.STATE_ATOL,max_step=0.5)
    f=s2.y[4]; firm=float(DAYS[np.argmax(f<=15)]) if f[-1]<=15 else float('nan')
    return g0,y[0],firm
for ppm in (0.0,0.01,0.1):
    _,_,base=two_phase(20,0,ppm)
    print("ppm",ppm,"unstored firm15 d",base)
    for Ts in (1,2,4,7,10):
        g0,g1,f=two_phase(Ts,28,ppm)
        print(f"  {Ts}C 28d gas end/start {g1/g0:9.3g}  post-storage firm15 {f:6.2f}  log contrast {math.log(max(f,0.5)/base):+.3f}")
