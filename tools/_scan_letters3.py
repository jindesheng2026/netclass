# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
NL = chr(10)
rows = c.execute("select id,resource_id,stem,options,answer from questions where pickable=1 and stem like ?", ("%" + NL + "、" + NL + "%",)).fetchall()
let = re.compile(r"(?:^|\n)[A-H][ \t]*(?=\n|$)")
hit = [(q, r) for q, r, s, o, a in rows if let.search(s or "")]
print("顿号落单 + 单字母独占 同时出现:", len(hit), "题")
cnt = collections.Counter(r for _, r in hit)
print("涉及卷", len(cnt), "每卷题数", cnt.most_common(12))
print("\n明细前 20:")
for q, r in hit[:20]: print("  qid", q, "rid", r)
