# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
TAIL=set("，、；：,;:")
OPEN=set("？?。．_）)】」")
rows=[]; n=0
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.answer,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.subject,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id
  WHERE q.stem IS NOT NULL"""):
    n+=1
    s=(r['stem'] or "").strip()
    if not s: continue
    if r['qtype'] not in ("solve","fill"): continue
    tail=s[-1]
    has_img="【IMG" in s
    # 悬空标点收束，且无句末标点/下划线
    if tail in TAIL and not any(ch in OPEN for ch in s[-3:]):
        inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
        rows.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],
          "学科":(r['subject'] or "").strip(),"长度":len(s),"含图":int(has_img),
          "在池":int(inpool),"答案":(r['answer'] or "")[:24].replace("\n"," "),
          "题干":s[:60],"卷名":(r['name'] or "")[:38]})
print("扫描",n,"命中",len(rows),"在池",sum(x['在池'] for x in rows))
import collections
print("题型",dict(collections.Counter(x['题型'] for x in rows)))
print("学科",dict(collections.Counter(x['学科'] for x in rows)))
print("含图",sum(x['含图'] for x in rows))
with open(r"data\export\题干半截悬空标点候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
c.close()
