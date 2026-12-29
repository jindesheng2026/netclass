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
# 安全组分档
safe=[]; conflict=[]
for k,v in cross.items():
    ans={an(x) for x in v if an(x)}
    (conflict if len(ans)>=2 else safe).append(v)
# 安全组：题型 × options 空否
stat=collections.Counter()
for v in safe:
    opts_empty=all((x["options"] or "").strip() in ("","[]") for x in v)
    for x in v:
        stat[(x["qtype"],"opt空" if opts_empty else "opt有")]+=1
print("安全副本按题型/选项:")
for k,c in stat.most_common(): print("  %-10s %-6s %d"%(k[0],k[1],c))
# 选择题/多选且 options 全空的安全副本（高风险误判）
risk=[]
for v in safe:
    if any(x["qtype"] in ("choice","multi") for x in v):
        if all((x["options"] or "").strip() in ("","[]") for x in v):
            risk.extend(v)
print("\n选择题但options全空的安全副本:",len(risk))
for x in risk[:10]:
    print("  #%d rid=%s [%s] 干:%s"%(x["id"],x["resource_id"],x["qtype"],qa._flat(x["stem"])[:40]))
# 扩大抽样 30 组核验
random.seed(23)
print("\n-- 安全组抽样30（看题干/选项是否真同）--")
same=0; diff=0
for v in random.sample(safe,min(30,len(safe))):
    stems={qa._flat(x["stem"]) for x in v}; opts={qa._flat(x["options"]) for x in v}
    if len(stems)==1 and len(opts)==1: same+=1
    else: diff+=1; print("  异质组:",[(x["id"],x["resource_id"]) for x in v])
print("同质组:",same," 异质组:",diff)
con.close()
