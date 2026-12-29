# -*- coding: utf-8 -*-
import os, sqlite3, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
d=con.execute("SELECT resource_id,stem FROM questions WHERE id=1202729").fetchone()
rid=d["resource_id"]; refs=re.findall(r"【IMG:([^】]*)】",d["stem"])
p=os.path.join(MED,str(rid))
fs=os.listdir(p) if os.path.isdir(p) else []
print("rid",rid,"refs",refs,"目录",len(fs))
for f in fs:
    if "q34" in f: print("  命中",f)
con.close()
