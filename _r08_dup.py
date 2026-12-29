# -*- coding: utf-8 -*-
import sqlite3, sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
for qid in (1252737,):
    r = c.execute("SELECT id,resource_id,seq,qtype,stem,answer,images,pickable,is_final FROM questions WHERE id=?", (qid,)).fetchone()
    if r:
        print("id", r[0], "rid", r[1], "seq", r[2], "qtype", r[3], "pick", r[7], "final", r[8])
        print("STEM:\n", r[4])
        print("ANSWER:", r[5])
        print("IMAGES:", (r[6] or "")[:120])
c.close()
