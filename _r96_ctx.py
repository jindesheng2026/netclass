# -*- coding: utf-8 -*-
import sqlite3, os, csv, re
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
LED=os.path.join(ROOT,"data","export","_r96_Ä符号处置台账_20261216.csv")
rows=[r for r in csv.DictReader(open(LED,encoding="utf-8-sig")) if r["状态"]=="待回源"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for r in rows:
    q=cur.execute("SELECT id,stem,analysis FROM questions WHERE id=?",(r["id"],)).fetchone()
    fld=r["field"]; txt=(q["stem"] if fld=="stem" else (q["analysis"] or ""))
    t=txt.replace("\n"," ")
    ctx=[m.start() for m in re.finditer("Ä",t)]
    print(f"#{q['id']} [{fld}] Ä×{len(ctx)}")
    for p in ctx[:4]:
        print("   …",t[max(0,p-18):p+18].strip(),"…")
con.close()
