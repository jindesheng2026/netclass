# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
ans=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
par=re.compile(r'[（(]([^（）()]{2,80})[)）]')
glue=re.compile(r'=\s*[0-9.\-–﹣+]+(?:[xyzkab][0-9.]*[+\-−﹣]?[xyzkab]?)*\s*[xyzkab]\s*=|=\s*[xyzkab]\s*[xyzkab]\s*=')
sep=re.compile(r'[；;，,、①②③④⑤⑥⑦⑧⑨\n]')
VAR=r'[xyzkabcrmn tlpuvw]'
UNIT=re.compile(VAR+r'\s*=\s*[−–﹣-]?[0-9]+(?:\.[0-9]+)?(?:/[0-9]+)?')
binL=re.compile(r'[0-9]?[xyzkab][+\-−﹣][0-9]?[xyzkab]')

def split_B(seg):
    units=[(m.start(),m.end(),m.group(0)) for m in UNIT.finditer(seg)]
    if len(units)<2: return None
    if units[0][0]!=0 or units[-1][1]!=len(seg): return None
    for a,b in zip(units,units[1:]):
        if b[0]!=a[1]: return None
    return '；'.join(u[2] for u in units)

FIELDS={'stem':0,'analysis':1,'answer':2}
pure=[]; rej=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    for fld,blob in FIELDS.items():
        text=q[fld] or ''
        for seg in par.findall(text):
            if seg.count('=')<2 or not glue.search(seg) or sep.search(seg): continue
            r=split_B(seg)
            if r: pure.append((q['id'],q['resource_id'],q['qtype'],q['pickable'],fld,seg,r))
            elif not binL.search(seg): rej.append((q['id'],q['resource_id'],q['pickable'],fld,seg))

from collections import Counter
print('pure 段',len(pure),'覆盖题',len(set(x[0] for x in pure)),'在池段',sum(1 for x in pure if x[3]==1))
print('pure 字段分布',Counter(x[4] for x in pure))
print('在池字段',Counter(x[4] for x in pure if x[3]==1))
print('rej 段',len(rej),'在池',sum(1 for x in rej if x[2]==1))
print('\nrej 残留纯解块候选:')
for x in rej[:20]: print('  ',x[0],x[3],x[4])

os.makedirs(r'E:\jin\netclass\scratch\D28',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D28\D28_pure候选.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','qtype','pickable','field','seg','fixed'])
    for x in pure: w.writerow(x)
print('\nCSV 已导出')
db.close()
