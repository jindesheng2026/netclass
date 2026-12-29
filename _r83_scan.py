# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
guide=["阅读以上","解答下列问题","阅读材料","阅读下面","请仔细阅读"]
cand=[]; n=0
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.analysis,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id"""):
    n+=1
    stem=r['stem'] or ""; ana=r['analysis'] or ""
    hit=[g for g in guide if g in ana]
    if hit and not any(g in stem for g in guide):
        # 题干偏短：剥离后有效字符 <20
        inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
        cand.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],"在池":int(inpool),
          "引导语":"/".join(hit),"题干":stem.replace("\n"," ")[:24],"卷名":(r['name'] or "")[:26]})
print("扫描",n,"阅读段错位候选",len(cand),"在池",sum(x['在池'] for x in cand))
print("学科不限，题型",dict(collections.Counter(x['题型'] for x in cand)))
with open(r"data\export\阅读题过程段错位候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    if cand:
        w=csv.DictWriter(f,fieldnames=list(cand[0].keys())); w.writeheader(); w.writerows(cand)
    else:
        f.write("题id,卷id,题号,题型,在池,引导语,题干,卷名\n")
c.close()
