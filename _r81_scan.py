# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
sep=re.compile(r'\s\|\s|\s\||\|\s')
abs_pat=re.compile(r'/\|[a-z0-9]+\||\|[a-z0-9]+\|')
cand=[]; n=0
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.analysis,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.subject,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id"""):
    n+=1
    for field,val in (("stem",r['stem']),("analysis",r['analysis'])):
        if not val or '|' not in val: continue
        if not abs_pat.search(val): continue
        hit=False
        for ln in val.split('\n'):
            s=ln.strip()
            if s.count('|')>=2 and sep.search(s) and abs_pat.search(s):
                hit=True; break
        if hit:
            inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
            cand.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"字段":field,"题型":r['qtype'],
              "学科":(r['subject'] or "").strip(),"在池":int(inpool),
              "样例":val.replace("\n"," ")[:40],"卷名":(r['name'] or "")[:28]})
            break
print("扫描",n)
print("绝对值竖线疑似误转表",len(cand),"在池",sum(x['在池'] for x in cand))
print("学科",dict(collections.Counter(x['学科'] for x in cand)))
print("字段",dict(collections.Counter(x['字段'] for x in cand)))
with open(r"data\export\绝对值竖线误转表候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(cand[0].keys())); w.writeheader(); w.writerows(cand)
c.close()
