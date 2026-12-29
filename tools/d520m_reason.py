# -*- coding: utf-8 -*-
import sqlite3, os, collections, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,cond_reason,stem,options,answer,analysis FROM questions WHERE pickable=1 AND coalesce(trim(cond_reason),'')<>'' AND coalesce(cond_bad,0)=0").fetchall()
bc=collections.Counter(x["cond_reason"][:20] for x in rows)
print("共",len(rows))
for k,v in bc.most_common(20): print("  ",v,k)
random.seed(151)
print("\n抽样20:")
for r in random.sample(rows,20):
    print("  #%d [%s] 原因:[%s] | %s"%(r["id"],r["qtype"],r["cond_reason"][:24],(r["stem"] or "").replace("\n"," ")[:32]))
con.close()
