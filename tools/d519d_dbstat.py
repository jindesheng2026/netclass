# -*- coding: utf-8 -*-
import sqlite3, os, sys, time
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
db=os.path.join(ROOT,"data","app.db")
st=os.stat(db)
print("app.db 大小: %.1f MB  修改时间: %s"%(st.st_size/1e6,time.strftime("%Y-%m-%d %H:%M:%S",time.localtime(st.st_mtime))))
con=sqlite3.connect(r"file:"+db+"?mode=ro",uri=True)
# 表结构
cols=[r[1] for r in con.execute("PRAGMA table_info(questions)")]
print("questions 列:",cols)
# 各表行数
for t in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    n=con.execute("SELECT COUNT(*) c FROM \"%s\""%t["name"]).fetchone()["c"]
    print("  表 %-28s %d"%(t["name"],n))
# 有无时间戳列可查最近删除
con.close()
