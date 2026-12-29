# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=[]
with open(r'E:\jin\netclass\scratch\D32\单符号_候选.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): rows.append(int(r['qid']))
out=[]
for qid in rows:
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: continue
    out.append('#%d rid%d qt=%s ans=[%s]'%(qid,q['resource_id'],q['qtype'],q['answer']))
    out.append('STEM: '+(q['stem'] or '').replace('\n',' / '))
    out.append('ANA: '+(q['analysis'] or '').replace('\n',' / ')[:300])
    out.append('')
open(r'E:\jin\netclass\scratch\D32\全字段_39.txt','w',encoding='utf-8').write('\n'.join(out))
print('written',len(rows))
db.close()
