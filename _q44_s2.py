# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("select id, resource_id, qtype, options, images from questions where pickable=1 and options like '%【IMG:%' ").fetchall()
print("options 含 IMG:", len(rows))
import collections
cnt = collections.Counter()
samples = []
for r in rows:
    t = tuple(r)
    n = t[3].count("【IMG:")
    cnt[n] += 1
    if n >= 3 and len(samples) < 8:
        samples.append(t)
print("按图数分布:", dict(sorted(cnt.items())))
for s in samples:
    print("=" * 60)
    print("#%-8s rid=%-7s qtype=%s" % (s[0], s[1], s[2]))
    print("opt:", s[3][:260])
    print("imgs:", (s[4] or "")[:120])
