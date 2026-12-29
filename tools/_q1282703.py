# -*- coding: utf-8 -*-
import sqlite3, os, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
row = c.execute("select id,resource_id,seq,stem,options,images,answer,pickable,has_answer from questions where id=1282703").fetchone()
print("ID", row[0], "rid", row[1], "seq", row[2], "pick", row[7], "ans", row[8])
print("STEM:", row[3])
print("OPTS:", row[4])
print("IMAGES:", row[5])
print("ANSWER:", (row[6] or "")[:200])
print("--- 引擎")
r = c.execute("select path,ext,stage,grade,subject,name from resources where id=?", (row[1],)).fetchone()
print(r)
d = os.path.join(r"E:\jin\netclass\data\media", str(row[1]))
print("--- 目录文件数", len(os.listdir(d)) if os.path.isdir(d) else "NO DIR")
if os.path.isdir(d):
    for f in sorted(os.listdir(d))[:20]:
        print("   ", f, os.path.getsize(os.path.join(d, f)))
