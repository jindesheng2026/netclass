# -*- coding: utf-8 -*-
"""从 _p0_clean 备份恢复被写坏的题干（只恢复指定题）"""
import sys, os, json, sqlite3, glob

APP = r"E:\jin\netclass"
BAK = os.path.join(APP, "data", "backup", "_p0_clean_20261205_232940.jsonl")
QIDS = [1176808, 1176811, 1176815, 1176818, 1178471, 1178479, 1178482]

con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
rows = {}
with open(BAK, encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        rows[d['id']] = d
print("备份含 %d 题" % len(rows))
n = 0
for qid in QIDS:
    d = rows.get(qid)
    if not d:
        print("  备份里没有 #%s" % qid); continue
    cur = con.execute("select stem, images from questions where id=?", (qid,)).fetchone()
    con.execute("update questions set stem=?, images=?, cond_bad=?, cond_reason=NULL where id=?",
                (d['stem'], d['images'], d['cond_bad'], qid))
    n += 1
    print("  恢复 #%s" % qid)
con.commit()
con.close()
print("恢复 %d 题" % n)
