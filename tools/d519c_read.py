# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[2171608,1842635,2176964,1866986,2196996,1944869,2146651,2146620,2186687,1904852,2199344,1954704,2185410,1896927]
for tid in ids:
    t=con.execute("SELECT * FROM questions WHERE id=?",(tid,)).fetchone()
    if not t: continue
    print("="*66)
    print("#%d rid=%s [%s] 池=%d seq=%d"%(t["id"],t["resource_id"],t["qtype"],t["pickable"],t["seq"]))
    print("【干】",(t["stem"] or "").replace("\n"," ")[:70])
    print("【选项】",(t["options"] or "")[:90])
    print("【答】",repr(t["answer"] or ""))
    print("【析】",(t["analysis"] or "").replace("\n"," ")[:120])
con.close()
