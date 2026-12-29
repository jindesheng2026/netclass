# -*- coding: utf-8 -*-
import sqlite3, unicodedata
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
s = c.execute("select stem from questions where id=1287180").fetchone()[0]
print("原字符：")
for ch in s:
    if ord(ch) > 0x2000:
        print("   U+%04X %s %s" % (ord(ch), ch, unicodedata.name(ch, "?")))
        break
# 统计这批题里的非常规字符
import collections
cnt = collections.Counter()
for qid, rid, st in c.execute("select id,resource_id,stem from questions where pickable=1 and (stem like ? or stem like ?)", ("%𝑥𝑥%", "%𝑐𝑐%")):
    for ch in st or "":
        if ord(ch) > 0x2FFF:
            cnt[ch] += 1
print("非常规字符:", [(hex(ord(k)), k, v) for k, v in cnt.most_common(10)])
