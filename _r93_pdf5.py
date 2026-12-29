# -*- coding: utf-8 -*-
import sqlite3, os, sys, fitz
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
jobs=[
 (731045,["新运算","3Ä","aÄb"],"731045"),
 (732546,["无解","二元一次方程组"],"732546"),
 (732803,["2x+3y","4","8y","幂"],"732803"),
 (734627,["AD","AB=AC","AD⊥BC"],"734627"),
 (736666,["2a+b+3c","a)/(2)","比例"],"736666"),
 (743297,["无解","方程"],"743297"),
]
for rid,kws,tag in jobs:
    r=c.execute("select path from resources where id=?",(rid,)).fetchone()
    print("="*60,tag)
    if not r or not os.path.exists(r["path"]):
        print("  MISSING",r["path"] if r else None); continue
    doc=fitz.open(r["path"])
    for i,page in enumerate(doc):
        t=page.get_text().replace("\n"," ")
        if any(k in t for k in kws):
            print("  p%d  %s"%(i+1,t[:130]))
    doc.close()
