# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for qid in (1271974,1272093):
    r=c.execute("SELECT id,qtype,stem,answer,images,pickable,is_final,opts_bad,has_answer FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*20,qid,"qtype",r['qtype'],"pk",r['pickable'],"fin",r['is_final'],"ob",r['opts_bad'],"ha",r['has_answer'])
    print("stem:\n",r['stem'])
    print("images",r['images'])
    print("answer",r['answer'][:40])
    bak=c.execute("SELECT field,old IS NOT NULL o,new IS NOT NULL n FROM _r72_bak WHERE id=?",(qid,)).fetchall()
    print("备份",[(x['field'],x['o'],x['n']) for x in bak])
c.close()
