# -*- coding: utf-8 -*-
# D519-B 跨rid重复分档 dry：安全去重 vs 答案冲突留档
import sqlite3, os, sys, re, collections, json, random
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
    key=(qa._flat(st), qa._flat(op), imgs)
    groups[key].append(r)
cross={k:v for k,v in groups.items() if len({x["resource_id"] for x in v})>=2}

def ans_norm(a):
    return qa._nz(a or "")
conflict_groups=[]; safe_groups=[]; empty_groups=[]
for k,v in cross.items():
    ans={ans_norm(x["answer"]) for x in v if ans_norm(x["answer"])}
    if len(ans)>=2:
        conflict_groups.append(v)
    elif len(ans)==0:
        empty_groups.append(v)
    else:
        safe_groups.append(v)

def completeness(x):
    return (1 if ans_norm(x["answer"]) else 0, len(qa._flat(x["analysis"] or "")), 1 if (x["options"] or "").strip() not in ("","[]") else 0)

safe_copies=0; keep=0; empty_copies=0
for v in safe_groups:
    v.sort(key=completeness, reverse=True)
    keep+=1; safe_copies+=len(v)-1
for v in empty_groups:
    v.sort(key=completeness, reverse=True)
    keep+=1; empty_copies+=len(v)-1
conf_copies=sum(len(v) for v in conflict_groups)

print("跨rid组:",len(cross)," 副本:",sum(len(v) for v in cross.values()))
print("答案一致(非空)组:",len(safe_groups)," 去重副本:",safe_copies)
print("答案全空组:",len(empty_groups)," 去重副本:",empty_copies)
print("答案冲突组:",len(conflict_groups)," 副本:",conf_copies)
print("\n可安全去重副本合计(非空一致+全空):",safe_copies+empty_copies)
print("冲突留档副本:",conf_copies)

# 抽样安全组核验
random.seed(11)
print("\n-- 安全组抽样 12 --")
for v in random.sample(safe_groups+empty_groups,min(12,len(safe_groups+empty_groups))):
    print("\nrid=%s n=%d"%({x["resource_id"] for x in v},len(v)))
    for x in v[:3]:
        print("  #%d rid=%s 答:[%s] 析长=%d 干:%s"%(x["id"],x["resource_id"],ans_norm(x["answer"])[:10],len(qa._flat(x["analysis"] or "")),qa._flat(x["stem"])[:34]))
con.close()
