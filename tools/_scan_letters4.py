# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
NL = chr(10)
rows = c.execute("select id,resource_id,stem from questions where pickable=1 and stem like ?", ("%" + NL + "、" + NL + "%",)).fetchall()
let = re.compile(r"(?:^|\n)[A-H][ \t]*(?=\n|$)")
rids = {r for q, r, s in rows if let.search(s or "")}
cnt = collections.Counter(r for _, r, _ in rows if let.search(_ or "") and False)
q = ",".join("?" * len(rids))
inf = c.execute("select id,ext,subject,question_count from resources where id in (%s)" % q, tuple(rids)).fetchall()
e = collections.Counter(x[1] for x in inf)
print("卷数", len(inf), "扩展名分布", dict(e))
s = collections.Counter(x[2] for x in inf)
print("学科分布", dict(s))
print("题量合计", sum(x[3] or 0 for x in inf))
