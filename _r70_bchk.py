# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for qid in (179089,240446,1949183):
    r=c.execute("SELECT id,analysis,qtype,pickable FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*20,"#",r['id'],r['qtype'],"pk=",r['pickable'])
    print(r['analysis'])
c.close()
