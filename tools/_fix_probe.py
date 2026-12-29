# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
print("resources 列:", [x[1] for x in c.execute("PRAGMA table_info(resources)")])
print("SUBJECTS:", __import__("config").SUBJECTS)
print("parse_status 取值:", c.execute("SELECT parse_status, COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC").fetchall())
ids = (16724,11671,11722,29389,1732,1734,45598,45685,20058,730518)
for i in ids:
    r = c.execute("SELECT id,name,subject,grade,stage,parse_status,quality,question_count FROM resources WHERE id=?", (i,)).fetchone()
    print(dict(r) if r else (i, "不存在"))
