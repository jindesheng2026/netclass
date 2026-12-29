# -*- coding: utf-8 -*-
import sqlite3, csv, os, re
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
CSV=os.path.join(ROOT,"data","export","_r93_Ä新定义符号候选_20261216.csv")
rows=[r for r in csv.DictReader(open(CSV,encoding="utf-8-sig")) if r["field"]=="stem"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for r in rows:
    q=cur.execute("SELECT id,resource_id,seq,qtype,stem,answer FROM questions WHERE id=?",(r["id"],)).fetchone()
    if not q: continue
    st=re.sub(r"\s+"," ",q["stem"] or "")
    print(f"#{q['id']} rid={q['resource_id']} seq={q['seq']} {q['qtype']} ans={q['answer']}")
    print("   ",st[:150])
con.close()
