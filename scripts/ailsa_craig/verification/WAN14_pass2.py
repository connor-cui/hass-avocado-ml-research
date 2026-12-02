import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2, numpy as np, csv
SRC=r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\source_figures\WAN14\exbotj_eru137_f0005.jpg"
OUT=r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\verification\pass2"
img=cv2.imread(SRC); im=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
# y calibration: inward tick centres (darkness-weighted), 0..9
yt=[553.5,523.9,492.52,462.46,432.77,401.4,371.66,341.72,310.72,280.64]
a,b=np.polyfit(yt,range(10),1); val=lambda y:a*y+b
print("slope %.5f int %.3f maxresid %.3f"%(a,b,max(abs(val(y)-k) for k,y in enumerate(yt))))
X0,Y0=80,270
reg=(im[Y0:565,X0:720]<90).astype(np.uint8)
op=cv2.morphologyEx(reg,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(6,6)))
n,l,st,c=cv2.connectedComponentsWithStats(op)
comps=[(st[i][0]+X0,st[i][1]+Y0,st[i][2],st[i][3],st[i][4]) for i in range(1,n)]
for cc in comps:
    if cc[0]>600: print("right comp",cc)
cats=[130,235.5,340,445,550,655]; days=[0,3,6,9,12,15]
d=im<110
res=[]
for xcat,day in zip(cats,days):
    # AC diamond = the highest (smallest y) marker blob within +-10 px of category centre, excluding axis-level blobs that are circles of rin at ~550
    cand=[cc for cc in comps if abs(cc[0]+cc[2]/2-xcat)<10 and cc[4]>60]
    cand.sort(key=lambda cc:cc[1])
    print(day,"cands",cand)
    x,y,w,h,area=cand[0]
    xc=x+(w-1)/2; ycn=y+(h-1)/2
    xi=int(round(xc))
    # upper whisker: contiguous dark pixels in centre columns above diamond top
    yy=y-1; top=None
    while yy>270 and d[yy,xi-1:xi+2].any(): top=yy; yy-=1
    lo=None; yy=y+h
    while yy<552 and d[yy,xi-1:xi+2].any(): lo=yy; yy+=1
    eu=None if top is None else val(top+0.5)-val(ycn)   # cap ~2px thick: centre ~top+0.5
    el=None if lo is None else val(ycn)-val(lo-0.5)
    res.append((day,xc,ycn,val(ycn),eu,el,(x,y,w,h,area),top,lo))
    print(day,"xc %.1f yc %.1f v %.2f eu %s el %s bbox h %d"%(xc,ycn,val(ycn),None if eu is None else round(eu,2),None if el is None else round(el,2),h))


# --- BR+12 diamond partly hidden behind grey RNAi-36 square; BR+15 diamond fully hidden.
# Trace the AC line (topmost dark run, darkness-weighted centre) on both segments and use the vertex / extrapolation.
g=im.astype(float)
def topline(x,y0=440,y1=552):
    cc=g[y0:y1,x]<100; idx=np.nonzero(cc)[0]; s=idx[0]; e=s
    while e+1<len(cc) and cc[e+1]: e+=1
    w=np.clip(255-g[y0+s-1:y0+e+2,x],0,None); r=np.arange(y0+s-1,y0+e+2); return float((r*w).sum()/w.sum())
s1=np.polyfit(list(range(456,538,2)),[topline(x) for x in range(456,538,2)],1)
s2=np.polyfit(list(range(563,643,2)),[topline(x) for x in range(563,643,2)],1)
xv=(s2[1]-s1[1])/(s1[0]-s2[0]); yv=np.polyval(s1,xv)
y15=np.polyval(s2,655.0)
print("BR+12 vertex x %.1f y %.1f v %.3f ; BR+15 extrap y %.1f v %.3f"%(xv,yv,val(yv),y15,val(y15)))
# BR+15 visible cap above grey square
xi=655; capr=[y for y in range(520,541) if g[y,xi-2:xi+3].min()<110]
print("BR+15 cap rows",capr)
day12=res[4]; top12=day12[7]
res[4]=(12,xv,yv,val(yv),None if top12 is None else val(top12+0.5)-val(yv),None,None,top12,None)
cap15=capr[0] if capr else None
res[5]=(15,655.0,y15,val(y15),None if cap15 is None else val(cap15+0.5)-val(y15),None,None,cap15,None)
notes={0:"diamond centre (bbox)",3:"diamond centre (bbox)",6:"diamond centre (bbox)",9:"diamond centre (bbox)",
 12:"diamond partly hidden by RNAi-36 grey square; value = intersection of traced AC line segments (diamond-top estimate 0.68, bbox 0.73); lower whisker hidden",
 15:"AC diamond fully hidden behind RNAi-36 square; value = AC line BR+12->BR+15 extrapolated to category x; small cap above square assumed AC (ambiguous)"}
col=img.copy()
with open(OUT+r"\WAN14.csv","w",newline="",encoding="utf-8") as fh:
    w=csv.writer(fh); w.writerow(["Series","Time (days)","Ethylene (uL/kg/h)","Error half-length","Notes"])
    for day,xc,yc,v,eu,el,bb,top,lo in res:
        e=[x for x in (eu,el) if x is not None]; err=float(np.mean(e)) if e else None
        w.writerow(["WAN14 Fig5B AC",day,round(v,2),"" if err is None else round(err,2),
          f"Stage BR+{day} (BR row = 0); {notes[day]}; err = mean of upper/lower whisker where both visible (upper {None if eu is None else round(eu,2)}, lower {None if el is None else round(el,2)}); error type not stated (3 biological x 3 technical reps); axis printed 'ml kg-1 hr-1' - taken as uL kg-1 h-1 (x1; mL would be 1000x and implausible), flagged; BR fruit harvested and held at room temp, sealed 4 h/day; tolerance +/-0.1"])
        X,Y=int(round(xc)),int(round(yc))
        cv2.drawMarker(col,(X,Y),(0,0,255),cv2.MARKER_CROSS,16,1)
        if eu is not None: cv2.circle(col,(X,int(round(yc-eu/abs(a)))),3,(255,0,0),1)
        cv2.putText(col,"%.2f"%v,(X-10,Y-14 if day<12 else 520+ (day-12)*2),cv2.FONT_HERSHEY_SIMPLEX,0.35,(0,0,255),1)
for k,y in enumerate(yt): cv2.line(col,(70,int(round(y))),(77,int(round(y))),(0,200,0),1)
cv2.imwrite(OUT+r"\WAN14_overlay.png",cv2.resize(col[265:580,40:720],None,fx=1.4,fy=1.4,interpolation=cv2.INTER_CUBIC))
print("written",[(r[0],round(r[3],2)) for r in res])
