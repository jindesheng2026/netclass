# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
for i in (2259493,):
    r=c.execute("select id,resource_id,seq,qtype,stem,options,answer,analysis,images,has_answer from questions where id=?",(i,)).fetchone()
    print(dict(r) if r else "NF")
