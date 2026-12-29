# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, random, statistics, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D25\D25_分层.csv',encoding='utf-8-sig')))
ok=[r for r in rows if r['cat']=='LONG_在位候选']
al=[int(r['ans_len']) for r in ok]
print("在位候选",len(ok),"长度中位",statistics.median(al),"P25",statistics.quantiles(al,n=4)[0],"P75",statistics.quantiles(al,n=4)[2])
print("ha",collections.Counter(r['ha'] for r in ok))
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
random.seed(3)
for r in random.sample(ok,24):
    d=db.execute("SELECT stem,answer,analysis,images,qtype FROM questions WHERE id=?",(int(r['qid']),)).fetchone()
    print("="*70)
    print(f"#{r['qid']} {d[4]} ans_len={len(d[1].strip())} imgs={len(d[3] or [])} ana={len((d[2] or '').strip())}")
    print(" STEM:",(d[0] or '')[:60].replace('\n','|'))
    print(" ANS :",repr(d[1])[:170])
db.close()
