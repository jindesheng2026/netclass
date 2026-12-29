# -*- coding: utf-8 -*-
# D518 卷内重复残余扫描（对齐 R12 口径）+ 完整度打分 dry
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
def key(st,op):
    return (nz(st).replace(" ","").replace("\n",""), nz(op).replace(" ","").replace("\n",""))

rows=con.execute("SELECT id,resource_id,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
g=collections.defaultdict(list)
for r in rows:
    k=key(r["stem"],r["options"])
    if len(k[0])<12: continue
    g[(r["resource_id"],k)].append(r)

def score(r):
    s=0
    if nz(r["answer"]): s+=2
    if len(nz(r["analysis"]))>=30: s+=2
    if nz(r["options"]): s+=1
    if re.search(r'【IMG:',nz(r["stem"])): s+=1
    return s

groups=[]; drop=[]
for (rid,k),rs in g.items():
    if len(rs)<2: continue
    rs.sort(key=score,reverse=True)
    keep=rs[0]
    for dup in rs[1:]:
        drop.append((dup["id"],rid,keep["id"],score(dup),score(keep),nz(dup["stem"])[:40].replace("\n"," ")))
    groups.append((rid,len(rs),keep["id"]))

print("重复组:",len(groups)," 可去重副本:",len(drop))
# 完整度：副本是否都比主条缺（干净度粗判）
worse=[d for d in drop if d[3]<d[4]]
print("副本完整度低于主条:",len(worse)," 持平:",len(drop)-len(worse))
print("\n--- 抽样 25 ---")
for d in drop[:25]:
    print("  #%d rid=%s 保#%d 分%d/%d 干:%s"%d)
con.close()
