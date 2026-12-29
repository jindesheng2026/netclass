# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for qid in (1271974,1272093):
    r=c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.options,q.answer,
     q.analysis,q.images,q.has_answer,q.pickable,q.is_final,q.opts_bad,r.name,r.path,r.grade,r.subject
     FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(qid,)).fetchone()
    print("="*30,"#",qid)
    if not r: print("NOT FOUND"); continue
    for k in ('rid','seq','qtype','has_answer','pickable','is_final','opts_bad','grade','subject','name'):
        print(f"  {k} = {r[k]!r}")
    print("  STEM:\n",r['stem'])
    print("  OPTIONS:",r['options'])
    print("  ANSWER:",r['answer'])
    print("  ANALYSIS:\n",r['analysis'])
    print("  IMAGES:",r['images'])
    print("  PATH:",r['path'])
c.close()
