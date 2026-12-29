# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
r=c.execute("select id,resource_id,seq,qtype,stem,options,answer,analysis,images,has_answer from questions where id=?",(1838921,)).fetchone()
for k in r.keys(): print(k,"=",repr(r[k]))
