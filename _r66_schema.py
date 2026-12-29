# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900)
# 表结构
for r in c.execute("SELECT sql FROM sqlite_master WHERE name='questions'"):
    print(r[0][:1500])
print("---max id---", c.execute("SELECT MAX(id),COUNT(*) FROM questions").fetchone())
print("---rid 738083 seq 范围---", c.execute("SELECT MIN(seq),MAX(seq),COUNT(*) FROM questions WHERE resource_id=738083").fetchone())
c.close()
