# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
# 既有 active 标
active=collections.defaultdict(set)
for x in con.execute("SELECT qid,flag FROM quality_flags WHERE active=1"):
    active[x["flag"]].add(x["qid"])
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
new=collections.defaultdict(list); hit=collections.Counter()
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"],
       "_subject":smap.get(r["resource_id"],"")}
    for flag,sev,detail in qa.check_q(q):
        hit[(flag,sev)]+=1
        if r["id"] not in active.get(flag,set()):
            new[flag].append((r["id"],r["resource_id"],sev,detail))
print("=== check_q 命中分布 ===")
for k,v in sorted(hit.items()): print(k,v)
print("\n=== 未挂标新命中 ===")
for f,lst in new.items():
    sev=collections.Counter(x[2] for x in lst)
    print(f, len(lst), dict(sev))
con.close()
