# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D24\D24_候选明细.csv',encoding='utf-8-sig')))
MARK=re.compile(r'(?:^|\s)([ABCD])(?=\s)')
def split_opts(stem):
    marks=[(m.group(1),m.start(),m.end()) for m in MARK.finditer(stem)]
    seq=[]; expect='ABCD'
    for mk in marks:
        if expect and mk[0]==expect[0]: seq.append(mk); expect=expect[1:]
    if len(seq)!=4: return None
    return [stem[seq[i][2]:(seq[i+1][1] if i+1<4 else len(stem))].strip() for i in range(4)]
# 结论：故本题选X/故选X/答案为X/X符合题意/X正确为答案
CONC=re.compile(r'(?:故本题选|故选|答案选|答案为|故答案为|选\s*)([ABCD])|[ABCD]\s*符合题意')
def concl_set(ana):
    s=set(CONC.findall(ana))
    out=set()
    for t in s:
        if isinstance(t,str) and t: out.add(t)
        elif isinstance(t,tuple):
            for x in t:
                if x: out.add(x)
    return out
res=[]
for r in rows:
    q=int(r['qid']); d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    stem,ans,ana=d[0],d[1],d[2] or ''
    parts=split_opts(stem)
    if not parts: continue
    if not ana.strip(): tag='NO_ANA'
    else:
        cc=concl_set(ana)
        tag='CONSIST' if ans in cc else ('NOCONCL' if not cc else 'CONFLICT')
    res.append(dict(qid=q,ans=ans,tag=tag))
from collections import Counter
print(Counter(x['tag'] for x in res))
for x in res:
    if x['tag'] in ('CONFLICT',): print(" 矛盾",x)
db.close()
