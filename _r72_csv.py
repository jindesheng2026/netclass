# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
TYPE_RE=re.compile(r"类型[一二三四五六七八九十]+、")
GUIDE=[("类型标题",TYPE_RE),("方法总结",re.compile(r"(规律)?方法总结")),
       ("解题技巧",re.compile(r"解题技巧|技巧提炼"))]
rows=[]
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.answer,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.subject,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id"""):
    s=r['stem'] or ""
    if not s: continue
    lines=s.split("\n"); body="\n".join(lines[1:])
    tags={k:bool(rx.search(s)) for k,rx in GUIDE}
    body_hit=any(rx.search(body) for _,rx in GUIDE)
    if not any(tags.values()): continue
    inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
    tail=" ".join(lines[-2:])[:80].replace("\n"," ")
    rows.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],
      "学科":(r['subject'] or "").strip(),"类型标题":int(tags['类型标题']),
      "方法总结":int(tags['方法总结']),"解题技巧":int(tags['解题技巧']),
      "正文残文":int(body_hit),"在池":int(inpool),
      "答案":(r['answer'] or "")[:30].replace("\n"," "),"卷名":(r['name'] or "")[:40],"尾部摘要":tail})
tight=[x for x in rows if x['正文残文']==1]
with open(r"data\export\讲义段落混入题干候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("总",len(rows),"定稿(正文残文)",len(tight),"在池",sum(x['在池'] for x in tight),"首行卷标题误伤",len(rows)-len(tight))
c.close()
