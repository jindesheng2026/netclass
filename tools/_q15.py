import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows=c.execute("select id,stem,options from questions where pickable=1 and (stem like '%）²%' or stem like '%）³%' or options like '%）²%' or options like '%）³%') limit 400").fetchall()
pat=re.compile(r'（(\d)）([²³])')
import collections
ctxs=[]
for r in rows:
    t=(r[1] or '')+' '+(r[2] or '')
    for m in pat.finditer(t):
        ctxs.append(t[max(0,m.start()-22):m.end()+16])
print("命中（数字）上标 次数:",len(ctxs))
for s in ctxs[:12]: print("  ",repr(s))
