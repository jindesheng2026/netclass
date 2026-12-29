# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]+)】')
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images FROM questions WHERE pickable=1").fetchall()
groups=collections.defaultdict(list)
for r in rows:
    st=r["stem"] or ""; op=r["options"] or ""
    if len(qa._flat(st))<12: continue
    imgs=tuple(sorted(set(IMG.findall(st)+IMG.findall(op))))
    groups[(qa._flat(st), qa._flat(op), imgs)].append(r)
cross={k:v for k,v in groups.items() if len({x["resource_id"] for x in v})>=2}
def an(x): return qa._nz(x["answer"] or "")
safe=[v for v in cross.values() if len({an(x) for x in v if an(x)})<2]
random.seed(7)
sample=random.sample(safe,min(100,len(safe)))
hetero=[]
for v in sample:
    if len({qa._flat(x["stem"]) for x in v})!=1 or len({qa._flat(x["options"]) for x in v})!=1:
        hetero.append(v)
print("抽样:",len(sample)," 异质组:",len(hetero))
for v in hetero:
    print("  异质:",[(x["id"],x["resource_id"],qa._flat(x["stem"])[:20]) for x in v])
# 答案占位比例（见试题解答内容/见解析/栏目名）
place=0; tot=0
for v in safe:
    for x in v:
        a=an(x)
        if a:
            tot+=1
            if a in ("见试题解答内容","见解析","略") or a.startswith("(") and len(a)<14:
                place+=1
print("非空答案:",tot," 占位/栏目名:",place)
con.close()
