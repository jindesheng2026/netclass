# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("SELECT id,qtype,stem,answer,analysis,pickable,is_final,opts_bad,has_answer FROM questions WHERE id=1282443").fetchone()
print("qtype",r['qtype'],"pk",r['pickable'],"fin",r['is_final'],"ob",r['opts_bad'],"ha",r['has_answer'])
print("stem:",r['stem'])
print("answer:",r['answer'],"ana空:",not (r['analysis'] or '').strip())
bak=c.execute("SELECT field,old IS NOT NULL o,new IS NOT NULL n FROM _r73_bak WHERE id=1282443").fetchall()
print("备份",[(x['field'],x['o'],x['n']) for x in bak])
c.close()
