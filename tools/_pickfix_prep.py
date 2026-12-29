# -*- coding: utf-8 -*-
import sys, os, sqlite3, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
expr = pick_rules.cond('questions', 'r.subject')
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
# 语法自检
c.execute("SELECT COUNT(*) FROM questions AS questions JOIN resources AS r ON questions.resource_id=r.id WHERE " + expr).fetchone()
print("cond() SQL 语法 OK，长度", len(expr))
print("当前 pickable=1:", c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("当前 pickable=0:", c.execute("SELECT COUNT(*) FROM questions WHERE pickable=0").fetchone()[0])
# 备份
dst = r"E:\jin\netclass\data\backup\_app_before_pickfix_%s.db" % time.strftime('%Y%m%d_%H%M%S')
t = time.time()
bak = sqlite3.connect(dst)
c.backup(bak)
bak.close()
print("已备份:", dst, os.path.getsize(dst)//1024//1024, "MB", "%.0fs" % (time.time()-t))
