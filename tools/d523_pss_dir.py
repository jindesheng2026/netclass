# -*- coding: utf-8 -*-
import os, sqlite3
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
for rid in (29021,36342,29512,19290):
    p=os.path.join(MED,str(rid))
    fs=sorted(os.listdir(p)) if os.path.isdir(p) else []
    print("rid",rid,"文件",len(fs),fs[:8])
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for rid in (29021,36342):
    n=con.execute("SELECT COUNT(*) c FROM questions WHERE resource_id=? AND pickable=1",(rid,)).fetchone()["c"]
    print("rid",rid,"在池题",n)
con.close()
