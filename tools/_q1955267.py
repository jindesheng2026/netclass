# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
r = c.execute("select id,resource_id,seq,qtype,stem,options,answer,analysis,images,pickable,has_answer from questions where id=1955267").fetchone()
print("id",r[0],"rid",r[1],"seq",r[2],"type",r[3],"pick",r[9],"ans",r[10])
print("--- STEM ---"); print(r[4])
print("--- OPTS ---"); print((r[5] or "")[:600])
print("--- ANSWER ---"); print((r[6] or "")[:300])
print("--- ANALYSIS ---"); print((r[7] or "")[:400])
print("--- IMAGES ---"); print(r[8])
res = c.execute("select path,ext,name,question_count,answer_count from resources where id=?", (r[1],)).fetchone()
print("--- RES ---"); print(res)
