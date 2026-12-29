# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
pat=re.compile(r'[a-zA-Z]\^[a-zA-Z][²³¹⁰\d]?\s*[−−-]\d')
rows=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in answ or q['id'] in mb: continue
    s=q['stem'] or ''
    if pat.search(s) and '^(' not in s:
        rows.append(dict(qid=q['id'],rid=q['resource_id'],qt=q['qtype'],pick=q['pickable'],ans=q['answer'],stem=s[:120]))
os.makedirs(r'E:\jin\netclass\scratch\D31',exist_ok=True)
p=r'E:\jin\netclass\scratch\D31\指数缺括号_候选.csv'
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('清单',len(rows),'在池',sum(1 for r in rows if r['pick']==1),p)
db.close()
