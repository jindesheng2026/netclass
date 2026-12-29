# -*- coding: utf-8 -*-
import sqlite3, os
c=sqlite3.connect(os.path.join(r"E:\jin\netclass","data","app.db")); cur=c.cursor()
print("total",cur.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("opts_bad",cur.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0])
print("pickable",cur.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("bak今日",cur.execute("SELECT COUNT(*) FROM _r99_bak WHERE ts>='20261216'").fetchone()[0])
c.close()
