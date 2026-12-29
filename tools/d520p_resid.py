# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"【\s*(答案|解析|解答|分析|详解|考点)\s*】|^\s*(答案|解析|解答|分析|详解|点睛)\s*[:：]|^\s*故答案为|^\s*故选")
rows=con.execute("""SELECT q.id,q.answer,q.analysis FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='answer_tag_trim' AND f.active=1 AND q.pickable=1""").fetchall()
resid=[]; clean=0
for r in rows:
    if TAG.search(r["answer"] or ""): resid.append(r)
    else: clean+=1
print("总",len(rows),"已干净",clean,"标签残留",len(resid))
for r in resid[:15]:
    print("  #%d 答:%r"%(r["id"],(r["answer"] or "")[:40]))
con.close()
