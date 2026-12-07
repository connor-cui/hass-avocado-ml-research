import sys,time,numpy as np,torch
torch.set_num_threads(1)
import study3c as C, study3b as S3B
param=sys.argv[1]
em=S3B.load_emulator(); obs,tr=C.synthetic(3,0,em)
M=C.Model(em,obs,param); q0=M.init(np.random.default_rng(0))
t=time.time(); out=C.nuts_chain(M.grad1,M.D,q0,300,100,0.8,seed=[0,0]); dt=time.time()-t
print(param,'time',round(dt),'s leap',round(out['mean_leapfrog'],1),'acc',round(out['accept'],2),'eps',out['eps'],'maxdepth',out['frac_max_depth'],'div',out['n_div'],flush=True)
