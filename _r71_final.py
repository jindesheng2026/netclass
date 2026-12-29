# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("SELECT id,qtype,stem,answer,analysis,pickable,is_final,opts_bad,has_answer FROM questions WHERE id=1953034").fetchone()
print("qtype:",r['qtype'],"pk:",r['pickable'],"fin:",r['is_final'],"ob:",r['opts_bad'],"ha:",r['has_answer'])
print("ans:",r['answer'])
print("stem:\n",r['stem'])
print("ana 末行:",r['analysis'].split('\n')[-1])
print("ana 含残文旧值 '3-1 = 1':", "3-1 = 1" in r['analysis'] or "3-1=1" in r['analysis'])
bak=c.execute("SELECT field,old IS NOT NULL o,new IS NOT NULL n FROM _r71_bak WHERE id=1953034").fetchall()
print("备份:",[(x['field'],x['o'],x['n']) for x in bak])
c.close()
