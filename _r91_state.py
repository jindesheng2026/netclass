# -*- coding: utf-8 -*-
import sqlite3, os, json
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db"); c.row_factory=sqlite3.Row
for qid in (1293744,1955370,1288704):
    r=c.execute("SELECT id,qtype,stem,answer,options,images,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*55)
    print(f"#{r['id']} [{r['qtype']}] ans={r['answer']!r}")
    print(" stem:",r['stem'])
    print(" opts:",r['options'])
    print(" images:",r['images'])
    print(" ana:",(r['analysis'] or "")[:70].replace("\n"," | "))
print("\n=== 库量 ===")
print("total",c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("opts_bad",c.execute("SELECT COUNT(*) FROM questions WHERE opts_bad=1").fetchone()[0])
print("pool",c.execute("SELECT COUNT(*) FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.has_answer=1 AND q.pickable=1 AND q.is_final=1 AND r.dup_of IS NULL AND COALESCE(q.opts_bad,0)=0").fetchone()[0])
c.close()
