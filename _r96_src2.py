# -*- coding: utf-8 -*-
import sqlite3, os, csv, collections
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
LED=os.path.join(ROOT,"data","export","_r96_Ä符号处置台账_20261216.csv")
rows=[r for r in csv.DictReader(open(LED,encoding="utf-8-sig")) if r["状态"]=="待回源"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
byrid=collections.defaultdict(list)
for r in rows:
    q=cur.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.has_answer,q.pickable,q.is_final,q.answer,q.stem,res.path
                     FROM questions q LEFT JOIN resources res ON res.id=q.resource_id WHERE q.id=?""",(r["id"],)).fetchone()
    if q: byrid[q["rid"]].append(q)
print("待回源题",len(rows),"涉及卷",len(byrid))
for rid,qs in byrid.items():
    p=qs[0]["path"] or ""
    print(f"\nrid={rid} 题数={len(qs)} path={p}")
    for q in qs:
        print(f"  #{q['id']} seq={q['seq']} {q['qtype']} ha={q['has_answer']} pick={q['pickable']} fin={q['is_final']} ans={str(q['answer'])[:12]}")
con.close()
