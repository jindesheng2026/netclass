# -*- coding: utf-8 -*-
import sqlite3, os, glob, time
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
cols = [r[1] for r in c.execute("PRAGMA table_info(questions)")]
print("questions 列:", cols)
# 最近修改的备份/删除台账 CSV
exp = r"E:\jin\netclass\data\export"
files = sorted(glob.glob(os.path.join(exp, "*.csv")), key=os.path.getmtime, reverse=True)[:12]
for f in files:
    print(time.strftime("%m-%d %H:%M", time.localtime(os.path.getmtime(f))), os.path.basename(f))
# 查 q_review_log 最近记录
print("\n最近 q_review_log:")
try:
    for r in c.execute("SELECT * FROM q_review_log ORDER BY rowid DESC LIMIT 10"):
        print(r)
except Exception as e:
    print("无 q_review_log:", e)
c.close()
