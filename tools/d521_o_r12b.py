# -*- coding: utf-8 -*-
import sqlite3, os
con=sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro",uri=True)
con.row_factory=sqlite3.Row
n=con.execute("""SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.flag='issue_r12_dup' AND f.active=1 AND q.pickable=1""").fetchone()["c"]
print("在池R12",n)
for r in con.execute("""SELECT q.id,q.resource_id,q.qtype,LENGTH(q.analysis) la FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.flag='issue_r12_dup' AND f.active=1 AND q.pickable=1 ORDER BY q.id LIMIT 20"""):
    print(r["id"],r["resource_id"],r["qtype"],"ana",r["la"])
con.close()
