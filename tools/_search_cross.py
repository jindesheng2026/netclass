# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = ("SELECT r.subject, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id "
     "WHERE q.stem LIKE '%欧姆定律%' GROUP BY 1 ORDER BY 2 DESC")
print("欧姆定律按学科:", c.execute(q).fetchall())
q2 = ("SELECT r.subject, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id "
      "WHERE q.stem LIKE '%摩擦力%' GROUP BY 1 ORDER BY 2 DESC")
print("摩擦力按学科:", c.execute(q2).fetchall())
