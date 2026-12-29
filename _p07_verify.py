# -*- coding: utf-8 -*-
import sqlite3, os, json, csv, random
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row
keep={}
with open(r"data/export/_p07_回源台账_20261216.csv",encoding="utf-8-sig") as f:
    for x in csv.DictReader(f): keep[int(x['id'])]=x
data={}
with open(r"data/export/_p07_分流_20261216.csv",encoding="utf-8-sig") as f:
    for x in csv.DictReader(f): data[int(x['id'])]=x
clean=[i for i in data if i not in keep]
ph=",".join("?"*len(clean))
lib={r['id']:r for r in c.execute(f"SELECT id,resource_id,seq,stem,options,answer,analysis FROM questions WHERE id IN ({ph})",clean)}
random.seed(11); samp=random.sample(clean,12)
for qid in samp:
    L=lib[qid]; opts=json.loads(L['options'] or "[]")
    print(f"\n#{qid} [{data[qid]['bucket']}] rid={L['resource_id']} ans={L['answer']!r}")
    print(" stem:",(L['stem'] or "")[:100])
    for i,o in enumerate(opts): print(f"   {chr(65+i)}. {str(o)[:45]}")
c.close()
