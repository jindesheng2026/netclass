# -*- coding: utf-8 -*-
import sqlite3, json, sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
r = cur.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,
    images,has_answer,pickable,is_final,opts_bad,txt_bad,txt_reason,kp
    FROM questions WHERE id=1252759""").fetchone()
if not r:
    print("NOT FOUND"); c.close(); sys.exit()
cols = ["id","rid","seq","qtype","stem","options","answer","analysis","images",
        "has_answer","pickable","is_final","opts_bad","txt_bad","txt_reason","kp"]
for k, v in zip(cols, r):
    print("="*8, k)
    print(v)
res = cur.execute("SELECT id,name,path,ext FROM resources WHERE id=?", (r[1],)).fetchone()
print("="*8, "resource")
print(res)
c.close()
