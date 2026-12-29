# -*- coding: utf-8 -*-
import sys, sqlite3, time, shutil, os
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("sqlite", sqlite3.sqlite_version)
print("question_fp 列:", [r[1] for r in c.execute("pragma table_info(question_fp)")])
print("question_fp 一行:", c.execute("select * from question_fp limit 1").fetchone())
print("磁盘剩余 GB:", round(shutil.disk_usage("E:\\").free/1e9, 1))
for kw in ("摩擦力", "欧姆定律"):
    t0 = time.time()
    n = c.execute("select count(*) from questions where stem like ?", ('%'+kw+'%',)).fetchone()[0]
    print(kw, n, "耗时 %.2fs" % (time.time()-t0))
t0 = time.time()
rows = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.subject='物理' and q.stem like ?", ('%摩擦力%',)).fetchone()[0]
print("物理+摩擦力", rows, "耗时 %.2fs" % (time.time()-t0))
