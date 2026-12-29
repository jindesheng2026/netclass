# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
# 同题：题干含“方程变形中”且选项含 c²+1
rows=cur.execute("""SELECT id,resource_id,seq,qtype,answer,stem,options,pickable,is_final
    FROM questions WHERE stem LIKE '%方程变形%' AND (options LIKE '%c²+1%' OR options LIKE '%c2+1%')""").fetchall()
for r in rows:
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']} ans={r['answer']} pick={r['pickable']} fin={r['is_final']}")
    print("  OPT:",r["options"])
print("---- 正数负数同题 ----")
rows2=cur.execute("""SELECT id,resource_id,seq,qtype,answer,stem,pickable,is_final,analysis
    FROM questions WHERE stem LIKE '%正数与负数%' OR stem LIKE '%正数和负数%'""").fetchall()
for r in rows2:
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']} ans={str(r['answer'])[:20]} pick={r['pickable']} fin={r['is_final']}")
    print("  STEM:",(r["stem"] or "")[:80])
con.close()
