# -*- coding: utf-8 -*-
import sqlite3, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
# 池内含 PUA 私有区字符（U+E000-U+F8FF）的题
rows = c.execute("select id,resource_id,stem from questions where pickable=1 and stem is not null").fetchall()
cnt = collections.Counter(); qset = set(); rid = collections.Counter()
charq = collections.Counter()
for qid, r, s in rows:
    found = [ch for ch in (s or "") if 0xE000 <= ord(ch) <= 0xF8FF]
    if found:
        qset.add(qid); rid[r] += 1
        for ch in found: charq[ch] += 1
print("含 PUA 字符的题:", len(qset), "涉及卷", len(rid))
print("字符分布:", [(hex(ord(k)), v) for k, v in charq.most_common(8)])
print("Top 卷:", rid.most_common(6))
