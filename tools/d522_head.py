# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
HEAD=re.compile(u"^\s*[（(]?[一二三四五六七八九十]+[）)、.．]\s*[（(]?本题?满分|^\s*第[一二三四五六七八九十]+[题讲]|本题满分\s*\d+\s*分|满分\s*\d+\s*分[）)]")
rows=con.execute("SELECT id,resource_id,qtype,stem FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    s=(r["stem"] or "").strip()
    if HEAD.search(s[:40]): hit.append((r,s[:40]))
print("大题头/分值行开头命中",len(hit))
for r,s in hit[:25]: print("  #%d [%s] %s"%(r["id"],r["qtype"],repr(s)))
con.close()
