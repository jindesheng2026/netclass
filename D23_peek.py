# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D23\D23_分层.csv',encoding='utf-8-sig')))
clean=[r for r in rows if r['cat']=='CLEAN_花括号待核']
print("CLEAN",len(clean))
for r in clean[:20]:
    q=int(r['qid'])
    d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    print("="*70)
    print(f"#{q} ans={d[1]!r}")
    print(" STEM:",(d[0] or '')[:120].replace('\n','|'))
    print(" ANA:",(d[2] or '')[:90].replace('\n','|'))
db.close()
