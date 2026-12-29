# -*- coding: utf-8 -*-
# D518 同卷重复双副本扫描 dry：同 rid、归一化题干相同、都在池
import sqlite3, os, sys, re, collections, hashlib
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
def norm(s):
    s=nz(s)
    imgs=tuple(sorted(re.findall(r'【IMG:([^】]+)】',s)))
    s=re.sub(r'【IMG:[^】]+】','',s)
    s=re.sub(r'\s+','',s)
    return s+"|"+",".join(imgs)
rows=con.execute("SELECT id,resource_id,stem,answer,options,pickable FROM questions WHERE pickable=1").fetchall()
g=collections.defaultdict(list)
for r in rows:
    imgs=tuple(sorted(re.findall(r'【IMG:([^】]+)】',nz(r["stem"]))))
    st=re.sub(r'\s+','',re.sub(r'【IMG:[^】]+】','',nz(r["stem"])))
    op=re.sub(r'\s+','',nz(r["options"]))
    h=hashlib.md5((str(r["resource_id"])+"|"+st+"|"+",".join(imgs)+"|"+op).encode()).hexdigest()[:12]
    g[(r["resource_id"],h)].append(r["id"])
dups={k:v for k,v in g.items() if len(v)>=2}
nq=sum(len(v) for v in dups.values())
print("同卷重复组:",len(dups)," 涉及在池题:",nq," 可去重副本:",nq-len(dups))
# 抽样
shown=0
for (rid,h),ids in dups.items():
    if shown>=15: break
    rs=con.execute("SELECT id,stem,answer FROM questions WHERE id IN (%s)"%",".join(map(str,ids))).fetchall()
    print("  rid=%s 副本=%s 答:%s"%(rid,ids,[nz(x["answer"])[:10] for x in rs]))
    print("      干:",nz(rs[0]["stem"])[:46].replace("\n"," "))
    shown+=1
con.close()
