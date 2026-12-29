# -*- coding: utf-8 -*-
# D519-B 跨rid重复 dry：导出主条/副本/冲突清单，核验主条完整度不弱于副本
import sqlite3, os, sys, re, collections, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
EXP=os.path.join(ROOT,"data","export")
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
def score(x):
    return (1 if an(x) else 0, len(qa._flat(x["analysis"] or "")),
            1 if (x["options"] or "").strip() not in ("","[]") else 0)

safe=[]; conflict=[]
for k,v in cross.items():
    ans={an(x) for x in v if an(x)}
    (conflict if len(ans)>=2 else safe).append(v)

os.makedirs(EXP,exist_ok=True)
loss=0; keep_rows=[]; drop_rows=[]; conf_rows=[]
for v in safe:
    v.sort(key=score, reverse=True)
    keep=v[0]
    for x in v[1:]:
        # 信息损失：副本有答案而主条无，或副本解析更长而主条解析为空
        if (an(x) and not an(keep)) or (len(qa._flat(x["analysis"] or ""))>0 and len(qa._flat(keep["analysis"] or ""))==0):
            loss+=1
        drop_rows.append((x["id"],x["resource_id"],keep["id"],an(x)[:20],qa._flat(x["stem"])[:40]))
    keep_rows.append((keep["id"],keep["resource_id"],len(v),an(keep)[:20],qa._flat(keep["stem"])[:40]))
for v in conflict:
    for x in v:
        conf_rows.append((x["id"],x["resource_id"],an(x)[:20],qa._flat(x["stem"])[:40]))

with open(os.path.join(EXP,"d519b_keep.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","组内副本数","answer","stem"]); w.writerows(keep_rows)
with open(os.path.join(EXP,"d519b_drop.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","主条qid","answer","stem"]); w.writerows(drop_rows)
with open(os.path.join(EXP,"d519b_conflict.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","answer","stem"]); w.writerows(conf_rows)

print("安全主条:",len(keep_rows)," 出池副本:",len(drop_rows))
print("冲突留档副本:",len(conf_rows))
print("信息损失组(副本比主条更完整):",loss)
# 副本里已挂 active 坏 flag 的数量
bad=set(r[0] for r in con.execute("SELECT qid FROM quality_flags WHERE active=1 AND flag<>?",("issue_r12_dup",)))
drop_bad=[d for d in drop_rows if d[0] in bad]
print("副本中已挂其它active坏flag:",len(drop_bad))
con.close()
