# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for tid in (1938702,1938704,1938701,2194480,1938706,1938711):
    t=con.execute("SELECT * FROM questions WHERE id=?",(tid,)).fetchone()
    if not t: continue
    print("="*70)
    print("#%d rid=%s [%s] 池=%d"%(t["id"],t["resource_id"],t["qtype"],t["pickable"]))
    print("【题干】",(t["stem"] or "").replace("\n"," ⏎ "))
    print("【选项】",(t["options"] or "")[:100])
    print("【答案】",repr(t["answer"] or ""))
    print("【解析】",(t["analysis"] or "").replace("\n"," ⏎ ")[:300])
con.close()
