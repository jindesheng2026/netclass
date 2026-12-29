# -*- coding: utf-8 -*-
import sqlite3, os, json
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
r = c.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,images,pickable,is_final,opts_bad,cond_bad,txt_bad FROM questions WHERE id=2184979").fetchone()
labels = ["id","rid","qtype","stem","options","answer","analysis","images","pickable","is_final","opts_bad","cond_bad","txt_bad"]
for l, v in zip(labels, r):
    s = str(v)
    print(f"\n[{l}] {s[:400]}")
c.close()
