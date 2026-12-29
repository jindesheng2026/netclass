# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0, r"E:\jin\netclass")
import db
IMGONLY = re.compile(r"^\[\s*【IMG:[^】]+】\s*\]$")
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("select id, resource_id, qtype, options, images, stem from questions where pickable=1 and qtype='choice' and options<>'[]'").fetchall()
print("choice 有选项:", len(rows))
hit = []
for r in rows:
    t = tuple(r)
    try:
        ops = json.loads(t[3])
    except Exception:
        continue
    if len(ops) != 4: continue
    if all(IMGONLY.match(o.strip()) for o in ops):
        hit.append((t[0], t[1], t[4] or "[]", t[5] or ""))
print("四选项纯图:", len(hit))
import collections
print("涉及卷:", len(set(h[1] for h in hit)))
for h in hit[:12]:
    print("#%-8s rid=%-7s imgs=%s | stem=%r" % (h[0], h[1], h[2][:60], h[3][:40].replace("\n", " ")))
