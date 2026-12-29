# -*- coding: utf-8 -*-
import sqlite3, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id, stem, options, answer, analysis from questions where pickable=1").fetchall()
ch = collections.Counter(); q = 0
for qid, st, op, an, al in rows:
    blob = (st or "") + (op or "") + (an or "") + (al or "")
    f = [x for x in blob if 0xE000 <= ord(x) <= 0xF8FF]
    if f:
        q += 1
        for x in f: ch[x] += 1
print("剩余", q, "题", len(ch), "种字符")
print([(hex(ord(k)), v) for k, v in ch.most_common(14)])
for k, v in ch.most_common(6):
    r = c.execute("select id, stem from questions where pickable=1 and stem like ? limit 1", ("%" + k + "%",)).fetchone()
    if r and r[1]:
        i = r[1].find(k)
        print(hex(ord(k)), "qid", r[0], repr(r[1][max(0,i-25):i+25]))
