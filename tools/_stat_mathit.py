# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id,resource_id,stem from questions where pickable=1 and (stem like ? or stem like ?)",
                 ("%𝑥𝑥%", "%𝑐𝑐%")).fetchall()
print("含 𝑥𝑥 或 𝑐𝑐 的题:", len(rows), "涉及卷", len({r for _, r, _ in rows}))
cnt = collections.Counter(r for _, r, _ in rows)
print("Top 卷:", cnt.most_common(8))
# 更宽的数学斜体区 U+1D400-1D7FF
import unicodedata
hit = 0; tot = 0
for qid, rid, s in c.execute("select id,resource_id,stem from questions where pickable=1 and stem is not null limit 60000"):
    tot += 1
    if any(0x1D400 <= ord(ch) <= 0x1D7FF for ch in (s or "")):
        hit += 1
print("抽样前 6 万题，含数学斜体区字符:", hit)
