# -*- coding: utf-8 -*-
import sqlite3, collections, os
DB=r'E:\jin\netclass\data\app.db'
con=sqlite3.connect(DB)
rows=con.execute("""SELECT r.stage,r.subject,COUNT(*) n,
  SUM(CASE WHEN q.has_answer=1 AND q.pickable=1 AND q.is_final=1 AND COALESCE(q.opts_bad,0)=0 AND r.dup_of IS NULL THEN 1 ELSE 0 END) pool
  FROM questions q JOIN resources r ON q.resource_id=r.id
  GROUP BY r.stage,r.subject ORDER BY n DESC""").fetchall()
print(f"{'stage':8s}{'subject':8s}{'题量':>9s}{'在池':>9s}")
for st,su,n,p in rows:
    print(f"{str(st):8s}{str(su):8s}{n:9d}{p:9d}")
con.close()
