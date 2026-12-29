# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D24\D24_候选明细.csv',encoding='utf-8-sig')))
def concl(ana):
    s=set()
    for m in re.finditer(r'(?:故本题选|故选|答案选|答案为|故答案为)\s*([ABCD])',ana): s.add(m.group(1))
    for m in re.finditer(r'([ABCD])\s*符合题意',ana): s.add(m.group(1))
    return s
res=[]
for r in rows:
    q=int(r['qid']); d=db.execute("SELECT answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    ans,ana=d[0],d[1] or ''
    if not ana.strip(): tag='NO_ANA'
    else:
        cc=concl(ana)
        tag='CONSIST' if ans in cc else ('NOCONCL' if not cc else 'CONFLICT')
    res.append((q,ans,tag))
from collections import Counter
print(Counter(x[2] for x in res))
for x in res:
    if x[2]=='CONFLICT': print(" 矛盾",x)
print("CONSIST:",[x[0] for x in res if x[2]=='CONSIST'])
db.close()
