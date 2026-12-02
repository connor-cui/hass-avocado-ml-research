import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2, numpy as np, csv
SRC=r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\source_figures\CHY24\uhae199f1.jpg"
OUT=r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\verification\pass2"
img=cv2.imread(SRC); im=img.astype(float)
B,G,R=im[...,0],im[...,1],im[...,2]; gray=im.mean(2)
# y calibration: left tick rows (sub-pixel from darkness weighting) at 0..14
ticks={0:288.0,2:273.0,4:258.1,6:243.2,8:228.4,10:213.8,12:198.8,14:184.0}
a,b=np.polyfit(list(ticks.values()),list(ticks.keys()),1); val=lambda y:a*y+b
print("slope %.4f units/px int %.3f resid"%(a,b),[round(val(y)-v,3) for v,y in ticks.items()])
bars={"30H":[(466,473),(518,524),(570,577),(622,629)],"20H":[(476,482),(528,534),(580,585),(632,637)],"15H":[(485,491),(537,543),(589,595),(641,647)]}
metric={"30H":lambda x:255-gray[:,x],"20H":lambda x:R[:,x]-G[:,x],"15H":lambda x:B[:,x]-R[:,x]}
stages=["BR","BR+5","BR+10","BR+15"]; days=[0,5,10,15]
def top_edge(prof,base=286):
    plateau=np.median(prof[base-2:base+1]); half=plateau/2
    y=base
    while y>175 and prof[y]>=half: y-=1
    # interpolate between y (below half) and y+1 (above half)
    return y+(half-prof[y])/(prof[y+1]-prof[y]), plateau
res=[]
for s,lst in bars.items():
    for (x0,x1),st,dy in zip(lst,stages,days):
        cs=[x0+1,x1-1] if x1-x0>=5 else [x0,x1]
        tops=[top_edge(metric[s](x))[0] for x in cs]
        yt=float(np.mean(tops)); v=val(yt)
        xc=(x0+x1)/2; xi=int(round(xc))
        # whisker: grey pixels above bar in centre +-1 columns, contiguous
        y=int(np.floor(yt))-1; top=None
        while y>176 and gray[y,xi-1:xi+2].min()<215: top=y; y-=1
        err=None
        if top is not None and (yt-top)>1.5:
            # refine: darkest row among top 2 rows of whisker (cap line centre)
            r=top+int(np.argmin([gray[top+j,xi-1:xi+2].min() for j in range(2)]))
            err=val(r)-v
        res.append((s,st,dy,xc,yt,v,err,tops))
        print(s,st,round(yt,2),round(v,2),None if err is None else round(err,2),[round(t,2) for t in tops], "topwhisk",top)
# overlay
big=cv2.resize(img[170:300,440:667],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
P=lambda x,y:(int(round((x-440)*4)),int(round((y-170)*4)))
for v,y in ticks.items(): cv2.line(big,P(449,y),P(456,y),(0,200,0),1)
with open(OUT+r"\CHY24.csv","w",newline="",encoding="utf-8") as fh:
    w=csv.writer(fh); w.writerow(["Series","Time (days)","Ethylene (uL/kg/h)","Error half-length","Notes"])
    for s,st,dy,xc,yt,v,err,tops in res:
        w.writerow([f"CHY24 Fig1F AC {s}",dy,round(v,2),"" if err is None else round(err,2),
          f"Stage {st}; time = days after breaker (fruit harvested at {s[:-1]} DPA, ripened on lab bench at room temp); bar top; whisker = SE per legend sentence placed after panel h (n>=6), whether it covers f is ambiguous; methods: >=3 fruit per closed container = 1 replicate, >=3 replicates; low-res image (7.4 px per unit), tolerance +/-0.2; axis nl g-1 h-1 = uL kg-1 h-1 (x1)"])
        x0=P(xc-4,yt)[0]; x1=P(xc+4,yt)[0]
        cv2.line(big,(x0,P(xc,yt)[1]),(x1,P(xc,yt)[1]),(0,0,255),1)
        if err is not None:
            ye=yt-err/abs(a); cv2.circle(big,P(xc,ye),3,(0,255,255),1)
        cv2.putText(big,"%.2f"%v,(P(xc,yt)[0]-12,P(xc,yt)[1]-6),cv2.FONT_HERSHEY_SIMPLEX,0.32,(0,0,255),1)
cv2.imwrite(OUT+r"\CHY24_overlay.png",big)
print("written")


