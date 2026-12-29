# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0, r"E:\jin\netclass")
import db
P1 = re.compile(r"[^（()）]{1,10}[)）][0-9]+")
P2 = re.compile(r"[a-z][2-9](?=[a-z])")
rows = db.qall("select id,resource_id,stem,options,analysis from questions where pickable=1")
cnt=collections.Counter(); qids=set(); rids=set(); ex=[]
for r in rows:
    hs=[]
    for f in ("stem","options","analysis"):
        t=r[f]
        if not t: continue
        for p in (P1,P2):
            for m in p.finditer(t):
                hs.append((f,m.group(0)[-8:]))
        if len(hs)>6: hs=hs[:6]
    if hs:
        qids.add(r["id"]); rids.add(r["resource_id"])
        if len(ex)<8: ex.append((r["id"],r["resource_id"],hs[:3],(r["stem"] or "")[:40]))
print("窄口径：命中题 %d，命中卷 %d"%(len(qids),len(rids)))
for e in ex: print("  ",e)
