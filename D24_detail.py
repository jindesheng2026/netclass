# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D24\D24_分层.csv',encoding='utf-8-sig')))
emb=[r for r in rows if r['cat']=='EMBED_四选项内嵌' and r['ans'] in ('A','B','C','D')]
MARK=re.compile(r'(?:^|\s)([ABCD])(?=\s)')
def split_opts(stem):
    marks=[(m.group(1),m.start(),m.end()) for m in MARK.finditer(stem)]
    seq=[]; expect='ABCD'
    for mk in marks:
        if expect and mk[0]==expect[0]: seq.append(mk); expect=expect[1:]
    if len(seq)!=4: return None
    return [stem[seq[i][2]:(seq[i+1][1] if i+1<4 else len(stem))].strip() for i in range(4)]
CONC=re.compile(r'(?:故选|答案选|答案为|故答案为|选\s*)([ABCD])')
out=[]
for r in emb:
    q=int(r['qid']); d=db.execute("SELECT stem,answer,analysis,rid FROM questions WHERE id=?",(q,)).fetchone() if False else db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    stem,ans,ana=d[0],d[1],d[2] or ''
    parts=split_opts(stem)
    if not parts or any(len(p)<2 for p in parts): continue
    if not ana.strip(): tag='NO_ANA'
    else:
        cc=set(CONC.findall(ana)); tag='CONSIST' if ans in cc else 'NOCONCL'
    out.append(dict(qid=q,ans=ans,tag=tag,A=parts[0][:60],B=parts[1][:60],C=parts[2][:60],D=parts[3][:60],ana=ana[:50].replace('\n','|')))
with open(r'E:\jin\netclass\scratch\D24\D24_候选明细.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['qid','ans','tag','A','B','C','D','ana']); w.writeheader(); w.writerows(out)
import collections
print(collections.Counter(x['tag'] for x in out),"共",len(out))
db.close()
