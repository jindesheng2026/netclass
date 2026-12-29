# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id, resource_id, seq, stem from questions where pickable=1 and length(stem) < 80").fetchall()
PAT = re.compile(r"^(?:\(\d{1,2}\)|（\d{1,2}）)\s*[A-DＡ-Ｄａ-ｄ]\s*(?:[、，,]?\s*(?:\(\d{1,2}\)|（\d{1,2}）)\s*[A-DＡ-Ｄａ-ｄ]\s*)+$")
hit = []
for qid, rid, seq, st in rows:
    s = re.sub(r"[ \t\r\n]", "", st or "")
    if PAT.match(s):
        hit.append((qid, rid, seq, (st or "")[:40]))
print("答案型题干", len(hit), "题，卷", len(set(h[1] for h in hit)))
for h in hit[:8]: print("  qid%s rid%s seq%s %r" % h)
p = r"E:\jin\netclass\data\export\答案型题干_20261205.csv"
import csv
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["题id","卷id","seq","题干原文"]); w.writerows(hit)
print("->", p)
