# -*- coding: utf-8 -*-
import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=900000)
tot=c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
ob=c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)!=0").fetchone()[0]
r=c.execute("SELECT id,qtype,has_answer,pickable,is_final,opts_bad,txt_bad,kp,images FROM questions WHERE id=1846805").fetchone()
print("total",tot,"opts_bad",ob); print(r)
c.close()
