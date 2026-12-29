# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, csv, re, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
FOOTER_RE=re.compile(r"页|微信|公众号|资料|课一练|分层练习|\.pdf|第\s*\d+\s*页|共\s*\d+\s*页")
rows=[]; n=0; bad_json=0
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.options,q.answer,
  q.pickable,q.is_final,q.opts_bad,r.subject,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id
  WHERE q.qtype='choice' AND q.options IS NOT NULL"""):
    n+=1
    try: opts=json.loads(r['options'] or "[]")
    except Exception: bad_json+=1; continue
    if not isinstance(opts,list): continue
    hits=[]
    for i,o in enumerate(opts):
        o=str(o)
        if FOOTER_RE.search(o) or len(o)>15:
            hits.append((i,o[:40]))
    if hits:
        inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0
        rows.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],
          "学科":(r['subject'] or "").strip(),"在池":int(inpool),
          "答案":(r['answer'] or "")[:10],"命中选项":" | ".join(f"{chr(65+i)}:{o}" for i,o in hits),
          "卷名":(r['name'] or "")[:38]})
print("扫描 choice",n,"坏json",bad_json,"命中",len(rows),"在池",sum(x['在池'] for x in rows))
print("学科",dict(collections.Counter(x['学科'] for x in rows)))
with open(r"data\export\选项混入页眉页码残文候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
c.close()
