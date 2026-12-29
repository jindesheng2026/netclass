# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
r=con.execute("SELECT * FROM questions WHERE id=224598").fetchone()
print("rid",r["resource_id"],"qtype",r["qtype"],"pickable",r["pickable"])
print("S:",repr(r["stem"]))
print("A:",repr(r["answer"]))
print("L:",repr(r["analysis"]))
mdir=os.path.join(MED,str(r["resource_id"]))
print("目录存在",os.path.isdir(mdir),"文件",os.listdir(mdir) if os.path.isdir(mdir) else [])
# 同卷 rid23309 其他在池题
n=con.execute("SELECT COUNT(*) c FROM questions WHERE resource_id=? AND pickable=1",(r["resource_id"],)).fetchone()["c"]
print("rid23309 在池题",n)
con.close()
