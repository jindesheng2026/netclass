# -*- coding: utf-8 -*-
import sqlite3, random, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = """select q.id, q.resource_id, q.seq, q.stem, q.answer, r.subject
       from questions q join resources r on q.resource_id=r.id
       where q.pickable=1 and q.has_answer=0 and q.answer is not null and trim(q.answer)<>''
         and r.subject in ('数学','物理','化学')"""
rows = c.execute(q).fetchall()
print("候选", len(rows), "卷", len(set(r[1] for r in rows)))
print("学科", collections.Counter(r[5] for r in rows))
random.seed(9)
for r in random.sample(rows, 10):
    print("\n qid%s rid%s [%s] ans=%r" % (r[0], r[1], r[5], (r[4] or "")[:50]))
    print("    stem:", (r[3] or "")[:80].replace("\n"," "))
