# -*- coding: utf-8 -*-
import csv, sqlite3, os
OUT=r"E:\jin\netclass\data\export"; DB=r"E:\jin\netclass\data\app.db"
p=os.path.join(OUT,"_p07_回源台账_20261216.csv")
rows=list(csv.DictReader(open(p,encoding="utf-8-sig")))
print("列:",list(rows[0].keys()))
idcol=next((c for c in rows[0].keys() if c.lower() in ("id","qid","question_id")),None)
tiercol=next((c for c in rows[0].keys() if "档" in c or "tier" in c.lower() or "类" in c),None)
print("id列:",idcol," 分档列:",tiercol)
con=sqlite3.connect(DB); cur=con.cursor()
from collections import defaultdict
stat=defaultdict(lambda:[0,0,0,0])  # total, opts_bad, noanswer, notpickable
for r in rows:
    if not idcol: break
    qid=r[idcol]
    t=r.get(tiercol,"") if tiercol else ""
    rr=cur.execute("SELECT opts_bad,has_answer,pickable FROM questions WHERE id=?",(qid,)).fetchone()
    s=stat[t]
    s[0]+=1
    if rr:
        if rr[0]: s[1]+=1
        if not rr[1]: s[2]+=1
        if not rr[2]: s[3]+=1
    else:
        s[0]-=1
for t,s in stat.items():
    print(f"{t}: 库内{s[0]} opts_bad={s[1]} 无答案={s[2]} 不可抽={s[3]}")
con.close()
