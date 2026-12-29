# -*- coding: utf-8 -*-
import sqlite3, os, collections
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for col in ("cond_bad","opts_bad","txt_bad"):
    r=con.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1 AND coalesce(%s,0)=1"%col).fetchone()
    print(col,"在池=1:",r["n"])
# cond_reason 非空但 cond_bad=0
r=con.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1 AND coalesce(trim(cond_reason),'')<>'' AND coalesce(cond_bad,0)=0").fetchone()
print("cond_reason 有值未判废:",r["n"])
# 抽样 cond_bad 在池
print("\ncond_bad 在池样例:")
for x in con.execute("SELECT id,resource_id,qtype,cond_reason,substr(stem,1,30) s FROM questions WHERE pickable=1 AND coalesce(cond_bad,0)=1 LIMIT 10"):
    print("  #%d [%s] %s | %s"%(x["id"],x["qtype"],x["cond_reason"],x["s"]))
con.close()
