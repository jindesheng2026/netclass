# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for rid in (29515,10343):
    peers=con.execute("SELECT id,qtype,stem,options,answer,analysis,pickable FROM questions WHERE resource_id=? ORDER BY id",(rid,)).fetchall()
    print("\nrid",rid,"卷内",len(peers),"在池",sum(1 for p in peers if p['pickable']==1))
    for p in peers[:10]:
        print("   #%d [%d] %s"%(p["id"],p["pickable"],(p["stem"] or "").replace("\n"," ")[:34]))
con.close()
