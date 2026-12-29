# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for x in c.execute("SELECT id,seq,qtype,has_answer,pickable,is_final,answer,substr(stem,1,60) s FROM questions WHERE resource_id=742003 AND id IN (2108356,2222623,2108357,2222624) ORDER BY id"):
    print(x['id'],x['seq'],x['qtype'],"ha",x['has_answer'],"pk",x['pickable'],"fin",x['is_final'],"|ans",x['answer'],"|",x['s'].replace("\n"," "))
c.close()
