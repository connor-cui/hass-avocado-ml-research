import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2, numpy as np, csv
SRC=r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\source_figures\GAR24\41598_2024_71792_Fig4_HTML_full.png"
OUT=r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\verification\pass2"
img=cv2.imread(SRC); g=img.astype(float).mean(2)
# y calibration: gridline/tick rows (darkness-weighted) for 0,5,10,15
def cen(x,r0,r1,ref=255.0):
    w=np.clip(ref-g[r0:r1+1,x],0,None); return float((np.arange(r0,r1+1)*w).sum()/w.sum())
tick={15:cen(1068,116,120),10:cen(1068,287,292),5:cen(1068,459,463),0:cen(1068,630,636)}
a,b=np.polyfit(list(tick.values()),list(tick.keys()),1); val=lambda y:a*y+b
print("ticks",{k:round(v,2) for k,v in tick.items()},"slope %.5f int %.3f"%(a,b),[round(val(y)-k,3) for k,y in tick.items()])
# Control (C, blue) boxes: x extent from blue-fill mask; rows from dark runs (box border/median) at x0+5, whiskers/outliers at centre
boxes={1:(1208,1244),2:(1390,1426),3:(1570,1608),4:(1752,1790)}
# manually identified row windows (from dark-run listing), refined by darkness-weighted centroid
spec={1:dict(q3=(412,416),med=(489,495),q1=(540,545),wtop=357,wbot=595,out=None),
      2:dict(q3=(298,302),med=(392,398),q1=(415,420),wtop=276,wbot=580,out=None),
      3:dict(q3=(377,382),med=None,q1=None,wtop=None,wbot=None,out=(597,610)),
      4:dict(q3=None,med=None,q1=(433,438),wtop=None,wbot=None,out=(520,531))}
res=[]
for d,(x0,x1) in boxes.items():
    xb=x0+5; xc=(x0+x1)/2; sp=spec[d]; o={}
    for k in ("q3","med","q1"):
        if sp[k]: o[k]=cen(xb,*sp[k],ref=200.0 if k!="med" else 170.0)
    if d==3:   # median band (4.6 px thick, from D1/D2) merged with bottom border; band starts at half-dark row 399.3
        o["med"]=399.3+2.3; o["q1"]=405.0
    if d==4:   # top border (centre ~403.0: half-grey row 402) merged with median band ending at 408.9
        o["q3"]=403.0; o["med"]=408.9-2.3
    if sp["wtop"]: o["wtop"]=float(sp["wtop"])
    if sp["wbot"]: o["wbot"]=float(sp["wbot"])
    if sp["out"]: o["out"]=cen(int(round(xc)),*sp["out"])
    v={k:val(y) for k,y in o.items()}
    res.append((d,xc,o,v)); print(d,{k:round(x,2) for k,x in v.items()})
col=img.copy()
with open(OUT+r"\GAR24.csv","w",newline="",encoding="utf-8") as fh:
    w=csv.writer(fh); w.writerow(["Series","Time (days)","Ethylene (uL/kg/h)","Error half-length","Notes"])
    for d,xc,o,v in res:
        mn=v.get("out",v.get("wbot",v["q1"])); mx=v.get("wtop",v["q3"])
        five=[mn,v["q1"],v["med"],v["q3"],mx]
        iqr2=(v["q3"]-v["q1"])/2
        note=("Boxplot median (value) of C=control, n=5 plants x 1 breaker fruit; Error half-length = IQR/2 (no SE/SD shown). "
              f"Q1={v['q1']:.2f}, Q3={v['q3']:.2f}, low={'outlier ' if 'out' in v else 'whisker '}{mn:.2f}, high={'whisker ' if 'wtop' in v else '(no upper whisker) '}{mx:.2f}. "
              f"If n=5 and R type-7 quartiles, these are the 5 sorted values; their mean={np.mean(five):.2f}. "
              "Time D{0} = measurement day {0} after breaker harvest (fruit left overnight before first assay); 250 mL jar 3 h; units nL/g fruit/hour = uL kg-1 h-1 (x1); tolerance +/-0.05").format(d)
        if d in (3,4): note+="; median merged with box border, located using median band thickness from D1/D2"
        w.writerow(["GAR24 Fig4B AC control (C)",d,round(v["med"],2),round(iqr2,2),note])
        X=int(round(xc))
        for k,y in o.items():
            cv2.line(col,(X+20,int(round(y))),(X+34,int(round(y))),(0,0,255) if k=="med" else (0,160,0),2)
        cv2.putText(col,"%.2f"%v["med"],(X+36,int(o["med"])+5),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,0,255),1)
for k,y in tick.items(): cv2.line(col,(1050,int(round(y))),(1072,int(round(y))),(255,0,255),2)
cv2.imwrite(OUT+r"\GAR24_overlay.png",col[:,1000:1850])
print("written")
