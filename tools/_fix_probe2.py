# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
print("表:", [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%pool%'")])
print("pool_block 列:", [x[1] for x in c.execute("PRAGMA table_info(pool_block)")])
print("pool_block 行数:", c.execute("SELECT COUNT(*), SUM(active) FROM pool_block").fetchone()[:])
for r in c.execute("SELECT * FROM pool_block LIMIT 3"): print(dict(r))
print("parse_status:", [tuple(x) for x in c.execute("SELECT parse_status, COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC")])
print("730518 现有题目样式:", [ (q[0], (q[1] or '')[:60]) for q in c.execute("SELECT id, stem FROM questions WHERE resource_id=730518 LIMIT 3")])
print("20058 题目学科倾向抽样:", [ (q[0], (q[1] or '')[:60]) for q in c.execute("SELECT id, stem FROM questions WHERE resource_id=20058 LIMIT 5")])
