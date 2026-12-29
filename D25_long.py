# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, statistics, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D25\D25_分层.csv',encoding='utf-8-sig')))
long=[r for r in rows if r['cat']=='LONG_长答案在位']
al=[int(r['ans_len']) for r in long]
print("LONG 答案长度 中位",statistics.median(al),"P25",statistics.quantiles(al,n=4)[0],"P75",statistics.quantiles(al,n=4)[2],"max",max(al))
print("ha",collections.Counter(r['ha'] for r in long))
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
import random
random.seed(7)
for r in random.sample(long,18):
    d=db.execute("SELECT stem,answer,analysis,images,qtype FROM questions WHERE id=?",(int(r['qid']),)).fetchone()
    print("="*70)
    print(f"#{r['qid']} {d[4]} ans_len={len(d[1].strip())} imgs={len(d[3] or [])}")
    print(" STEM:",(d[0] or '')[:70].replace('\n','|'))
    print(" ANS :",repr(d[1])[:200])
    print(" ANA :",(d[2] or '')[:60].replace('\n','|'))
db.close()
