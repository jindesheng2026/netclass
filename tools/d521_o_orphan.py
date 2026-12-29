# -*- coding: utf-8 -*-
import sqlite3
con=sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro",uri=True)
con.row_factory=sqlite3.Row
print("孤儿标对应题状态：")
for r in con.execute("""SELECT
  SUM(CASE WHEN q.id IS NULL THEN 1 ELSE 0 END) deleted,
  SUM(CASE WHEN q.pickable=0 THEN 1 ELSE 0 END) off,
  SUM(CASE WHEN q.pickable=1 THEN 1 ELSE 0 END) inpool,
  COUNT(*) c
  FROM quality_flags f LEFT JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND (q.pickable=0 OR q.id IS NULL)"""):
    print(dict(r))
# 按 flag 拆
print("\n按 flag：已删 / 出池")
for r in con.execute("""SELECT f.flag,
  SUM(CASE WHEN q.id IS NULL THEN 1 ELSE 0 END) del,
  SUM(CASE WHEN q.pickable=0 THEN 1 ELSE 0 END) off
  FROM quality_flags f LEFT JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND (q.pickable=0 OR q.id IS NULL) GROUP BY f.flag ORDER BY del+off DESC"""):
    print("  %-22s 已删%d 出池%d"%(r["flag"],r["del"],r["off"]))
con.close()
