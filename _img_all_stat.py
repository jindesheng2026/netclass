# -*- coding: utf-8 -*-
"""全库 IMG 存在性统计：总数/缺失数/缺失中能在 rid±1 找到的数"""
import sys, os, re, collections
sys.path.insert(0, r"E:\jin\netclass")
import db

IMG = re.compile(r"【IMG:([^】]+)】")
BASE = r"E:\jin\netclass\data\media"
COND = "stem like '%【IMG:%' or options like '%【IMG:%' or answer like '%【IMG:%' or analysis like '%【IMG:%'"
tot = collections.Counter(); miss = collections.Counter(); pairfix = 0; hopeless = 0
samples = []
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    cur = 0
    while True:
        rows = conn.execute(
            "select id,resource_id,stem,options,answer,analysis from questions where id>? and (%s) "
            "order by id limit 5000" % COND, (cur,)).fetchall()
        if not rows:
            break
        for r in rows:
            cur = r[0]
            for i, c in enumerate(("stem", "options", "answer", "analysis")):
                for f in IMG.findall(r[i + 2] or ""):
                    fn = os.path.basename(f); tot[c] += 1
                    if os.path.exists(os.path.join(BASE, str(r[1]), fn)):
                        continue
                    miss[c] += 1
                    if os.path.exists(os.path.join(BASE, str(r[1] + 1), fn)):
                        pairfix += 1
                    else:
                        hopeless += 1
                        if len(samples) < 8:
                            samples.append((r[0], r[1], c, fn))
        if cur % 50000 < 5000:
            print("…id=%d  累计图 %d 缺 %d" % (cur, sum(tot.values()), sum(miss.values())), flush=True)
print("总数", dict(tot))
print("缺失", dict(miss))
print("缺失中 rid+1 可救 %d / 彻底无图 %d" % (pairfix, hopeless))
for s in samples:
    print("  无图:", s)
