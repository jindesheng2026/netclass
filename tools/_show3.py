# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid in (1178471, 1176826, 1178469):
    r = c.execute("select id,resource_id,seq,qtype,stem,options,images,pickable,cond_bad from questions where id=?", (qid,)).fetchone()
    print("=== #%s 卷%s seq%s %s pickable=%s cond_bad=%s" % (r[0],r[1],r[2],r[3],r[7],r[8]))
    print("stem:", r[4][:300])
    print("opts:", (r[5] or '')[:200])
    print("imgs:", r[6])
c.close()
