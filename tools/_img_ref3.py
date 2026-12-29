# -*- coding: utf-8 -*-
import sys, sqlite3, json
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("== emf 引用样本 ==")
for (s,) in c.execute("SELECT images FROM questions WHERE images LIKE '%.emf%' LIMIT 5"):
    print(repr(s)[:300])
print("== tiff 引用样本 ==")
for (s,) in c.execute("SELECT images FROM questions WHERE images LIKE '%.tiff%' LIMIT 5"):
    print(repr(s)[:300])
print("== 一条普通题 images ==")
print(c.execute("SELECT id, images FROM questions WHERE images LIKE '%p44505_002%' LIMIT 1").fetchone())
print("== resources.path 样本 ==")
for r in c.execute("SELECT id, path, name FROM resources LIMIT 3"): print(r)
