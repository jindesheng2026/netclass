# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
rows=[]
for r in con.execute("SELECT id,resource_id,seq,stem,analysis FROM questions WHERE pickable=1"):
    an=nz(r["analysis"])
    if len(an)<60: continue
    m=re.search(r'\n\s*(\d{1,2})\s*[\.、]\s*(解|题|如图|已知|计算|设|证明|化简)',an[-140:])
    if m and str(m.group(1))!=str(r["seq"]):
        rows.append((r["id"],r["resource_id"],r["seq"],m.group(0).strip(),nz(r["stem"])[:34].replace("\n"," "),an[-90:].replace("\n"," ")))
print("尾部串题候选:",len(rows))
os.makedirs(os.path.join(ROOT,"data","export"),exist_ok=True)
with open(os.path.join(ROOT,"data","export","d518_anl_next.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","seq","mark","stem","tail"]); w.writerows(rows)
for x in rows:
    print("  #%d rid=%s seq=%s [%s] %s"%(x[0],x[1],x[2],x[3],x[4]))
con.close()
