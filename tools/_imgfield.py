# -*- coding: utf-8 -*-
import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
r = c.execute("select analysis, stem, answer from questions where id=1784621").fetchone()
print("ANALYSIS:", repr(r[0]))
print("STEM repr:", repr(r[1]))
# 全库扫：images 不是合法 JSON 数组的题
tot = c.execute("select count(*) from questions where images is not null and images not in ('','[]')").fetchone()[0]
bad = c.execute("select count(*) from questions where images is not null and images not in ('','[]') and images not like '[%'").fetchone()[0]
print("\nimages 非空题", tot, "其中不以 [ 开头", bad)
rows = c.execute("select id,resource_id,substr(images,1,80) from questions where images is not null and images not in ('','[]') and images not like '[%' limit 8").fetchall()
for x in rows: print("  ", x)
