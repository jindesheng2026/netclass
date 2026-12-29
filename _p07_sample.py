# -*- coding: utf-8 -*-
import sqlite3, os, json, csv, random
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row
data={}
with open(r"data/export/_p07_分流_20261216.csv",encoding="utf-8-sig") as f:
    for x in csv.DictReader(f): data[int(x['id'])]=x
ids=[i for i,x in data.items() if x['bucket']=="clean_candidate"]
ph=",".join("?"*len(ids))
lib={r['id']:r for r in c.execute(f"SELECT id,resource_id,seq,stem,options,answer,analysis FROM questions WHERE id IN ({ph})",ids)}
random.seed(7)
samp=random.sample(ids,12)
for qid in samp:
    L=lib[qid]; opts=json.loads(L['options'] or "[]")
    print(f"\n#{qid} rid={L['resource_id']} seq={L['seq']} ans={L['answer']!r}")
    print(" stem:",(L['stem'] or "")[:90])
    for i,o in enumerate(opts): print(f"   {chr(65+i)}. {str(o)[:40]}")
c.close()
