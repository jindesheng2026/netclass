# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
rowsB=[]; n=0
frac=re.compile(r"\([^()]*\)\s*/\s*\([^()]*\)")
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.answer,q.pickable,q.is_final,
  q.opts_bad,q.has_answer,r.subject,r.name FROM questions q
  LEFT JOIN resources r ON r.id=q.resource_id"""):
    n+=1; ans=r['answer'] or ""
    if "/" not in ans: continue
    if frac.search(ans): continue  # 分式分数线
    parts=[x.strip() for x in ans.split("/") if x.strip()]
    if len(parts)<4: continue      # 成对主答案×等价变形，至少四段
    if not all(2<=len(x)<=24 for x in parts): continue
    inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
    rowsB.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],
      "学科":(r['subject'] or "").strip(),"在池":int(inpool),"答案":ans[:50],"段数":len(parts),
      "卷名":(r['name'] or "")[:32]})
print("扫描",n,"B 四段成对副本",len(rowsB),"在池",sum(x['在池'] for x in rowsB),
      "学科",dict(collections.Counter(x['学科'] for x in rowsB)))
with open(r"data\export\答案等价副本候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rowsB[0].keys())); w.writeheader(); w.writerows(rowsB)
c.close()
