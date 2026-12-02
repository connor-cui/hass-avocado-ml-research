import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2, numpy as np
im=cv2.imread(r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\source_figures\BAR12\PP_197483_gs_f4.jpg",0)
d=im<128
def runs(x,y0=560,y1=1000):
    c=d[y0:y1,x]; out=[];s=None
    for i,v in enumerate(c):
        if v and s is None: s=i
        if not v and s is not None: out.append((s+y0,i-1+y0)); s=None
    if s is not None: out.append((s+y0,y1-1))
    return out
xc=lambda k: 91.5+57.5*(k-0.5)
for k in range(1,11):
    x=int(round(xc(k)))
    print(k,x,"C",runs(x)," L",runs(x-10)," R",runs(min(x+10,690)))
