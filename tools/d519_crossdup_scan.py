# -*- coding: utf-8 -*-
# D519 跨 rid 重复副本扫描 dry：同题被多份试卷重复入库
import sqlite3, os, sys, re, collections, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]+)】')
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
groups=collections.defaultdict(list)
for r in rows:
    st=r["stem"] or ""; op=r["options"] or ""
    if len(qa._flat(st))<12: continue
    imgs=sorted(set(IMG.findall(st)+IMG.findall(op)))
    key=(qa._flat(st), qa._flat(op), tuple(imgs))
    groups[key].append(r)
cross={k:v for k,v in groups.items() if len({x["resource_id"] for x in v})>=2}
print("在池题:",len(rows)," 重复组(同rid内已去):",sum(len(v) for v in groups.values()) and len(groups))
print("跨rid重复组:",len(cross)," 副本总数:",sum(len(v) for v in cross.values()))
# 组大小分布
size=collections.Counter(len(v) for v in cross.values())
print("组大小分布:",dict(sorted(size.items())))
# rid 数分布
ridn=collections.Counter(len({x["resource_id"] for x in v}) for v in cross.values())
print("rid数分布:",dict(sorted(ridn.items())))
# 答案一致性
def ans_ok(a):
    a=qa._nz(a or "")
    return a and a not in qa._ANS_GENERIC if hasattr(qa,"_ANS_GENERIC") else bool(a)
conflict=0; multi=0
for k,v in cross.items():
    ans={qa._nz(x["answer"] or "") for x in v if qa._nz(x["answer"] or "")}
    if len(ans)>=2: conflict+=1
print("答案非空且不一致组:",conflict)
# 抽样
import random; random.seed(5)
print("\n-- 抽样组 --")
for v in random.sample(list(cross.values()),min(10,len(cross))):
    print("\n组 rid=%s 题数=%d"%({x["resource_id"] for x in v},len(v)))
    for x in v[:3]:
        print("  #%d rid=%s 答:%s 干:%s"%(x["id"],x["resource_id"],qa._nz(x["answer"])[:12],qa._flat(x["stem"])[:40]))
con.close()
