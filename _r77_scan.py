# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
rowsA=[]; rowsB=[]; n=0
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.answer,q.analysis,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.subject,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id"""):
    n+=1
    ana=r['analysis'] or ""
    ans=r['answer'] or ""
    inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
    # A: 有点评，缺分析与解答/详解
    if "【点评】" in ana and "【分析】" not in ana and ("【解答】" not in ana and "【详解】" not in ana):
        rowsA.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],
          "学科":(r['subject'] or "").strip(),"在池":int(inpool),
          "解析头":ana[:40].replace("\n"," "),"卷名":(r['name'] or "")[:32]})
    # B: 答案含 / 且疑似两组等价副本（斜杠两侧长度相近，出现两次相同骨架）
    if ans.count("/")>=1 and len(ans)>6:
        parts=[x.strip() for x in ans.split("/") if x.strip()]
        if len(parts)>=2:
            # 两组：前半与后半互为括号/符号变形，简单判：段数偶数且每段长度 2~20
            if all(2<=len(x)<=24 for x in parts) and len(parts)%2==0:
                rowsB.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],
                  "学科":(r['subject'] or "").strip(),"在池":int(inpool),"答案":ans[:48],"段数":len(parts),
                  "卷名":(r['name'] or "")[:32]})
print("扫描",n)
print("A 缺分析解答",len(rowsA),"在池",sum(x['在池'] for x in rowsA),"学科",dict(collections.Counter(x['学科'] for x in rowsA)))
print("B 答案双份副本",len(rowsB),"在池",sum(x['在池'] for x in rowsB),"学科",dict(collections.Counter(x['学科'] for x in rowsB)))
with open(r"data\export\解析缺分析解答候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rowsA[0].keys())); w.writeheader(); w.writerows(rowsA)
with open(r"data\export\答案等价副本候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rowsB[0].keys())); w.writeheader(); w.writerows(rowsB)
c.close()
