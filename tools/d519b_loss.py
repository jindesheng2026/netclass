# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, csv, random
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
def score(x): return (1 if an(x) else 0, len(qa._flat(x["analysis"] or "")), 1 if (x["options"] or "").strip() not in ("","[]") else 0)

bad=set(r[0] for r in con.execute("SELECT qid FROM quality_flags WHERE active=1 AND flag<>?",("issue_r12_dup",)))
loss=[]; keep_bad=0; total=0
for k,v in cross.items():
    ans={an(x) for x in v if an(x)}
    if len(ans)>=2: continue
    v.sort(key=score, reverse=True); keep=v[0]
    if keep["id"] in bad: keep_bad+=1
    for x in v[1:]:
        total+=1
        if (an(x) and not an(keep)) or (len(qa._flat(x["analysis"] or ""))>0 and len(qa._flat(keep["analysis"] or ""))==0):
            loss.append(v)
print("出池副本:",total," 主条挂坏flag:",keep_bad," 信息损失组:",len(loss))
print("\n-- 信息损失组样例 --")
for v in loss[:8]:
    v.sort(key=score,reverse=True)
    print("\nrid=%s"%({x["resource_id"] for x in v}))
    for x in v:
        print("  #%d 答:[%s] 析长=%d 干:%s"%(x["id"],an(x)[:12],len(qa._flat(x["analysis"] or "")),qa._flat(x["stem"])[:30]))
con.close()
