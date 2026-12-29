# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D28\D28_pure候选.csv',encoding='utf-8-sig')))
stem=[r for r in rows if r['field']=='stem' and r['pickable']=='1']
seen=set()
for r in stem:
    if r['qid'] in seen: continue
    seen.add(r['qid'])
    q=db.execute("SELECT stem,qtype FROM questions WHERE id=?",(r['qid'],)).fetchone()
    print(f"#{r['qid']} {q['qtype']}: {q['stem'][:150]}")
    print('-'*90)
db.close()
