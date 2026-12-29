# -*- coding: utf-8 -*-
import sqlite3, json, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db")
print("改前 diff_star 分布:", dict(c.execute("SELECT diff_star, COUNT(*) FROM questions GROUP BY 1").fetchall()))
print("改前 压轴:", c.execute("SELECT COUNT(*) FROM questions WHERE is_final=1").fetchone()[0])
row = c.execute("SELECT value FROM settings WHERE key='diff_thr'").fetchone()
print("改前 settings diff_thr:", row[0] if row else None)
n = c.execute("SELECT COUNT(*) FROM questions WHERE points LIKE '%,%'").fetchone()[0]
print("points 里含多个标签的题:", n)
c.close()
