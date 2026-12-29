# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for r in c.execute("SELECT id,seq,qtype,has_answer,pickable,is_final,substr(stem,1,70) s,substr(analysis,1,40) a FROM questions WHERE resource_id=739554 ORDER BY seq"):
    print(r['id'],r['seq'],r['qtype'],"ha",r['has_answer'],"pk",r['pickable'],"fin",r['is_final'],"|",(r['s'] or '').replace("\n"," "))
c.close()
