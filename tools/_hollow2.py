# -*- coding: utf-8 -*-
import sqlite3, re, collections, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id, resource_id, seq, stem, images, answer from questions where pickable=1 and length(stem) < 60").fetchall()
SRC = re.compile(r"^(?:（[^）]{4,60}）|\([^)]{4,60}\))")
ANSKEY = re.compile(r"^[\s（）()0-9A-Za-z．.．、，,；;：:\n]*$")
cls = collections.Counter(); ansq = []
for qid, rid, seq, st, im, an in rows:
    s = st or ""
    body = SRC.sub("", s)
    hasimg = "【IMG:" in body
    plain = re.sub(r"[\s\.．，,、；;：:（）()\-—_]+", "", body)
    if hasimg:
        cls["图主体（正常）"] += 1
    elif len(plain) < 4 and plain:
        cls["纯答案/纯字母"] += 1
        ansq.append((qid, rid, seq, s.strip()[:50]))
    elif not plain:
        cls["完全空"] += 1
    else:
        cls["短但像题目"] += 1
print(dict(cls))
print("纯答案类 卷数", len(set(a[1] for a in ansq)))
for a in ansq[:10]: print("  qid%s rid%s seq%s %r" % a)
