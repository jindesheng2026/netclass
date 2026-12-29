# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id, resource_id, seq, stem, images from questions where pickable=1 and length(stem) < 60").fetchall()
SRC = re.compile(r"^(?:（[^）]{4,60}）|\([^)]{4,60}\))")
real = lambda t: sum(1 for ch in t if ch.isalnum())
hollow = []
for qid, rid, seq, st, im in rows:
    s = st or ""
    body = SRC.sub("", s)
    body = re.sub(r"【IMG:[^】]*】", "", body)
    body = re.sub(r"[\s\.．，,、；;：:（）()\-—_]+", "", body)
    if real(body) < 6:
        hollow.append((qid, rid, seq, s.strip()[:70]))
print("短题干总数", len(rows), "其中空壳(去来源/图/标点后实字<6):", len(hollow))
print("涉及卷", len(set(h[1] for h in hollow)))
for h in hollow[:12]:
    print("  qid%s rid%s seq%s %r" % h)
