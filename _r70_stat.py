# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row

def load(fn):
    with open(os.path.join(r"data\export",fn),encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

for fn in ("solve混入填空候选_20261216.csv","解析末行标题残文候选_20261216.csv"):
    rows=load(fn)
    inpool=sum(1 for r in rows if r['在池']=='1')
    qt=collections.Counter(r.get('题型','') for r in rows)
    print(fn,"总数",len(rows),"在池",inpool)

# 本题是否还在 B 名单
b=load("解析末行标题残文候选_20261216.csv")
print("本题 1949183 在 B 名单:", any(r['题id']=='1949183' for r in b))

# B 类按题型分布（回库 join）
ids=[int(r['题id']) for r in b]
if ids:
    ph=",".join("?"*len(ids))
    dist=collections.Counter()
    for r in c.execute(f"SELECT qtype,pickable FROM questions WHERE id IN ({ph})",ids):
        dist[(r['qtype'],r['pickable'])]+=1
    for k,v in sorted(dist.items()): print("  B",k,v)
c.close()
