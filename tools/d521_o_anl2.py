# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[524302,524305,524371,543313,545274,545277,1267093,1267121,1267336,1267446,1267645,1268274,2250602]
for i in ids:
    r=con.execute("SELECT id,resource_id,pickable,stem,answer FROM questions WHERE id=?",(i,)).fetchone()
    d=os.path.join(MED,str(r["resource_id"]))
    files=os.listdir(d) if os.path.isdir(d) else []
    print("#%d rid=%s pickable=%s 目录文件%d 题面/答案长%d/%d"%(i,r["resource_id"],r["pickable"],len(files),len(r["stem"] or ""),len(r["answer"] or "")))
    # 目录里找前缀样本
    if files: print("     样本:",files[:3])
con.close()
