import sys, csv, re, html
sys.stdout.reconfigure(encoding="utf-8")
SRC=r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\source_figures\CAN09\CAN09_PMC2705034_article.html"
OUT=r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig\verification\pass2\CAN09.csv"
t=open(SRC,encoding="utf-8").read()
i=t.find("Table I."); blk=t[i:]; blk=blk[:blk.find("</table>")]
cells=[html.unescape(re.sub(r"<[^>]+>","",c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",blk,flags=re.S)]
# locate AC rows: 'AC','H',6 values,'W',6 values
k=cells.index("AC"); print(cells[k:k+18])
rows={}
rows["H"]=cells[k+2:k+8]; assert cells[k+1]=="H"
kw=cells.index("W",k); assert kw-k<=9; rows["W"]=cells[kw+1:kw+7]
print(rows)
with open(OUT,"w",newline="",encoding="utf-8") as fh:
    w=csv.writer(fh); w.writerow(["Series","Time (days)","Ethylene (uL/kg/h)","Error half-length","Notes"])
    for tr,lab in (("H","healthy"),("W","water-wounded")):
        for j,v in enumerate(rows[tr]):
            stage="MG (31 dpa)" if j<3 else "RR (42 dpa)"; dpi=j%3+1
            num,letter=v.split()[0],v.split()[1] if len(v.split())>1 else ""
            w.writerow([f"CAN09 Table I AC {tr} {stage.split()[0]}",dpi,float(num),"",
              f"Table value; AC {lab} fruit harvested {stage}; time = days post inoculation/wounding (dpi); letter '{letter}'; no error reported in table; nL g-1 FW h-1 = uL kg-1 h-1 (x1); 20 C, 500-mL jar 1 h"])
print("written")

