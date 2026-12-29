# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
# 各 flag active 题数 & 其中在池/池外
rows=con.execute("""
 SELECT f.flag, f.sev, f.active, q.pickable, COUNT(*) c
 FROM quality_flags f LEFT JOIN questions q ON q.id=f.qid
 GROUP BY f.flag, f.sev, f.active, q.pickable ORDER BY c DESC""").fetchall()
agg=collections.defaultdict(lambda:[0,0,0])  # flag -> [active, 在池active, 池外active]
for r in rows:
    a=agg[r["flag"]]
    if r["active"]: a[0]+=r["c"]
    if r["active"] and r["pickable"]==1: a[1]+=r["c"]
    if r["active"] and r["pickable"]==0: a[2]+=r["c"]
print("%-22s %8s %8s %8s"%("flag","active","在池","池外"))
for f,a in sorted(agg.items(),key=lambda kv:-kv[1][0]):
    print("%-22s %8d %8d %8d"%(f,a[0],a[1],a[2]))
con.close()
