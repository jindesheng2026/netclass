# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, csv
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
TYPE_RE=re.compile(r"类型[一二三四五六七八九十]+、")
keys=["方法总结","解题技巧"]
rows=[]
n=0
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.answer,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id
  WHERE q.stem IS NOT NULL"""):
    n+=1
    s=r['stem'] or ""
    hit_type=bool(TYPE_RE.search(s))
    hit_keys=[k for k in keys if k in s]
    if hit_type or hit_keys:
        inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
        rows.append({
            "id":r['id'],"rid":r['rid'],"seq":r['seq'],"qtype":r['qtype'],
            "type_title":hit_type,"meth_summary":("方法总结" in s),"tips":("解题技巧" in s),
            "inpool":int(bool(inpool)),"ans":(r['answer'] or "")[:30].replace("\n"," "),
            "name":(r['name'] or "")[:40]
        })
print("扫描题数",n,"命中",len(rows),"在池",sum(x['inpool'] for x in rows))
import collections
print("按题型",collections.Counter(x['qtype'] for x in rows))
print("含类型标题",sum(x['type_title'] for x in rows),
      "含方法总结",sum(x['meth_summary'] for x in rows),
      "含解题技巧",sum(x['tips'] for x in rows))
with open(r"data\export\讲义段落混入题干候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())) if rows else None
    if w: w.writeheader(); w.writerows(rows)
c.close()
