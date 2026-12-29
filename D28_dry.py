# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
ans=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
par=re.compile(r'[（(]([^（）()]{2,80})[)）]')
glue=re.compile(r'=\s*[0-9.\-–﹣+]+(?:[xyzkab][0-9.]*[+\-−﹣]?[xyzkab]?)*\s*[xyzkab]\s*=|=\s*[xyzkab]\s*[xyzkab]\s*=')
sep=re.compile(r'[；;，,、①②③④⑤⑥⑦⑧⑨\n]')
VAR=r'[xyzkabcrmn tlpuvw]'
UNIT=re.compile(VAR+r'\s*=\s*[−–﹣-]?[0-9]+(?:\.[0-9]+)?(?:/[0-9]+)?')
def split_B(seg):
    units=[(m.start(),m.end(),m.group(0)) for m in UNIT.finditer(seg)]
    if len(units)<2: return None
    if units[0][0]!=0 or units[-1][1]!=len(seg): return None
    for a,b in zip(units,units[1:]):
        if b[0]!=a[1]: return None
    return '；'.join(u[2] for u in units)

hits={}  # qid -> {field: [(seg,fixed)]}
for q in db.execute("SELECT id,resource_id,qtype,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    for fld in ('stem','analysis','answer'):
        text=q[fld] or ''
        segs=[s for s in par.findall(text) if s.count('=')>=2 and glue.search(s) and not sep.search(s)]
        fix=[(s,split_B(s)) for s in segs]
        fix=[(s,f) for s,f in fix if f]
        if fix:
            hits.setdefault(q['id'],{'rid':q['resource_id'],'qt':q['qtype'],'pick':q['pickable'],'f':{}})
            hits[q['id']]['f'][fld]=fix

pool=[v for v in hits.values() if v['pick']==1]
print('pure 总题',len(hits),'在池题',len(pool))
from collections import Counter
print('在池题字段覆盖',Counter(f for v in pool for f in v['f']))
print('护栏复核: 候选题命中 gold/ans/mb =',len([k for k in hits if k in gold or k in ans or k in mb]))

# dry-run diff 抽样在池 30
print('\n--- dry-run 抽样 ---')
n=0
for qid,v in hits.items():
    if v['pick']!=1: continue
    for fld,fix in v['f'].items():
        for s,f in fix:
            print(f"#{qid} {fld}: ({s}) => ({f})")
            n+=1
    if n>=30: break
db.close()
