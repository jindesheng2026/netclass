# -*- coding: utf-8 -*-
import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=900000)
tot=c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
pk=c.execute("SELECT COUNT(*) FROM questions WHERE has_answer=1 AND pickable=1 AND COALESCE(opts_bad,0)=0").fetchone()[0]
ob=c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)!=0").fetchone()[0]
print("total",tot,"pickable",pk,"opts_bad",ob)
r=c.execute("SELECT id,qtype,has_answer,pickable,is_final,opts_bad,txt_bad,kp FROM questions WHERE id=1283556").fetchone()
print(r)
c.close()
