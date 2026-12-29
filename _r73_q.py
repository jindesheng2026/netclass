# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.options,q.answer,
 q.analysis,q.images,q.has_answer,q.pickable,q.is_final,q.opts_bad,q.cond_bad,q.txt_bad,
 r.name,r.path,r.grade,r.subject,r.ext
 FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(1282443,)).fetchone()
if not r: print("NOT FOUND"); c.close(); sys.exit()
for k in ('rid','seq','qtype','has_answer','pickable','is_final','opts_bad','cond_bad','txt_bad','grade','subject','ext','name'):
    print(f"  {k} = {r[k]!r}")
print("  STEM repr:\n",repr(r['stem']))
print("  OPTIONS:",r['options'])
print("  ANSWER:",r['answer'])
print("  ANALYSIS:\n",repr(r['analysis']))
print("  IMAGES:",r['images'])
print("  PATH:",r['path'])
c.close()
