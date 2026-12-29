# -*- coding: utf-8 -*-
import sqlite3, os, json, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
pat=re.compile(r"__([^_].*?)__")
pool=[]
for r in c.execute("""SELECT q.id,q.seq,q.stem,q.answer FROM questions q LEFT JOIN resources r ON q.resource_id=r.id
 WHERE q.qtype='fill' AND q.has_answer=1 AND q.pickable=1 AND q.is_final=1 AND r.dup_of IS NULL AND COALESCE(q.opts_bad,0)=0"""):
    m=pat.search(r['stem'] or "")
    if m and m.group(1).strip():
        pool.append((r['id'],r['seq'],m.group(1).strip()[:30],(r['answer'] or '')[:20],r['stem'][:70].replace("\n"," ")))
print("pool",len(pool))
for x in pool[:60]:
    print(x[0],x[1],"|空里:",x[2],"|答:",x[3],"|",x[4])
c.close()
