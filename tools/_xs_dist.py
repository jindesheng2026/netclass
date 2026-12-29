# -*- coding: utf-8 -*-
import sys, sqlite3, re, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("subject 分布:", c.execute("SELECT subject, COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC").fetchall())
# 路径里像学科的目录段
rows = c.execute("SELECT subject, path FROM resources").fetchall()
kws = ('语文','数学','英语','物理','化学','生物','历史','地理','道法','道德与法治','科学','政治')
def path_subj(p):
    p = p or ''
    hit = []
    for k in kws:
        if k in p: hit.append(k)
    return hit
cnt = collections.Counter()
for s, p in rows:
    hs = path_subj(p)
    cnt[(s, tuple(hs[:2]))] += 1
for k, v in cnt.most_common(24):
    print(k, v)
