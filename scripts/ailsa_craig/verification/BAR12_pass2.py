import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2, numpy as np, csv
SRC=r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\source_figures\BAR12\PP_197483_gs_f4.jpg"
OUT=r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\verification\pass2"
im=cv2.imread(SRC,0); d=im<128
# y calibration: outward tick centres (rows) for 0,5,...,25
ticks={0:991,5:905,10:818,15:731.5,20:645,25:556}
a,b=np.polyfit(list(ticks.values()),list(ticks.keys()),1)
val=lambda y:a*y+b
print("y->v slope %.5f int %.3f; resid"%(a,b),[round(val(y)-v,2) for v,y in ticks.items()])
xc=lambda k: 91.5+57.5*(k-0.5)   # category centres between outward x ticks (axis 91.5, ticks every 57.5 px)
def legend(x,y): return 150<=x<=245 and 775<=y<=900
def runs(x,y0=560,y1=995):
    c=d[y0:y1,x]; out=[];s=None
    for i,v in enumerate(c):
        if v and s is None: s=i
        if not v and s is not None: out.append((s+y0,i-1+y0)); s=None
    if s is not None: out.append((s+y0,y1-1))
    return out
def ac_centre(x):
    for s,e in runs(x):
        if e-s+1>=5 and not legend(x,s):
            if e>=987:  # merged with x axis: line top edge + half thickness (7px line)
                return s+3.0
            return (s+e)/2
    return None
rows=[]
XOFF=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
for k in range(1,11):
    X=xc(k)
    L=[] if k==1 else [(X-dd,ac_centre(int(round(X-dd)))) for dd in range(7,19)]
    R=[(X+dd,ac_centre(int(round(X+dd)))) for dd in range(7,19)] if k<10 else []
    est=[]; ps=[]
    for side in (L,R):
        side=[(x,y) for x,y in side if y is not None]
        if len(side)>=4:
            p=np.polyfit([x for x,_ in side],[y for _,y in side],1); ps.append(p)
    if len(ps)==2 and abs(ps[0][0]-ps[1][0])>0.3:
        print("   kink x %.1f"%((ps[1][1]-ps[0][1])/(ps[0][0]-ps[1][0])))
    X=X+XOFF
    est=[np.polyval(p,X) for p in ps]
    yc=float(np.mean(est))
    # error bar: rows above the line where a horizontal cap spans >=7 of 11 columns around X
    xi=int(round(X)); cap=None; capx=None
    for y in range(int(yc)-80,int(yc)-3):
        if y<560: continue
        w=d[y,xi-8:xi+9]
        if w.sum()>=8 and not legend(xi,y):
            cx=int(round(np.mean(np.nonzero(w)[0])))+xi-8
            # cap must be connected to the line by a whisker
            if d[y:int(yc),cx-1:cx+2].any(1).all():
                cap=y; capx=cx; break
    if capx is not None: print("   whisker x",capx)
    err=None if cap is None else val(cap+1)-val(yc)   # cap thickness ~3 px, centre = cap+1
    rows.append((k,X,yc,val(yc),err,est))
    print(k,round(X,1),round(yc,1),round(val(yc),2),None if err is None else round(err,2),[round(e,1) for e in est])





col=cv2.imread(SRC)
with open(OUT+r"\BAR12.csv","w",newline="",encoding="utf-8") as fh:
    w=csv.writer(fh); w.writerow(["Series","Time (days)","Ethylene (uL/kg/h)","Error half-length","Notes"])
    for k,X,yc,v,err,est in rows:
        n=["Line vertex (no markers); value from left/right segment fits extrapolated to category x+1 px"]
        if k<=3: n.append("line merges with x-axis and l1/l2 curves; value ~ resolution limit; error bar may belong to any of the three overlapping series")
        if k==4: n.append("small cap just above line; error close to line half-width")
        w.writerow(["BAR12 Fig4B AC detached MG",k,round(v,2),"" if err is None else round(err,2),"; ".join(n)+"; units nl g-1 h-1 = uL kg-1 h-1 (x1); tolerance +/-0.2"])
        cv2.drawMarker(col,(int(round(X)),int(round(yc))),(0,0,255),cv2.MARKER_CROSS,14,2)
        if err is not None:
            ye=int(round(yc-(err/abs(a))))
            cv2.line(col,(int(round(X))+6,int(round(yc))),(int(round(X))+6,ye),(255,0,0),1)
            cv2.circle(col,(int(round(X))+6,ye),3,(255,0,0),-1)
        cv2.putText(col,"%.2f"%v,(int(X)-18,int(yc)-14 if k>3 else 960-12*(k%2)),cv2.FONT_HERSHEY_SIMPLEX,0.35,(0,0,200),1)
for v,y in ticks.items(): cv2.line(col,(70,int(y)),(90,int(y)),(0,200,0),1)
cv2.imwrite(OUT+r"\BAR12_overlay.png",col[540:1040,:])
print("written")
