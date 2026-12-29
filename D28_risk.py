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
UNIT=re.compile(VAR+r'\s*=\s*([−–﹣-]?[0-9]+(?:\.[0-9]+)?(?:/[0-9]+)?)')
def split_B(seg):
    units=[(m.start(),m.end(),m.group(0),m.group(1)) for m in UNIT.finditer(seg)]
    if len(units)<2: return None,[]
    if units[0][0]!=0 or units[-1][1]!=len(seg): return None,[]
    for a,b in zip(units,units[1:]):
        if b[0]!=a[1]: return None,[]
    return '；'.join(u[2] for u in units),units

multi=[]; frac=[]; dec=[]
for q in db.execute("SELECT id,resource_id,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    for fld in ('stem','analysis','answer'):
        for seg in par.findall(q[fld] or ''):
            if seg.count('=')<2 or not glue.search(seg) or sep.search(seg): continue
            r,units=split_B(seg)
            if not r: continue
            for u in units:
                v=u[3]
                if '/' in v: frac.append((q['id'],seg,v))
                elif '.' in v: dec.append((q['id'],seg,v))
                elif len(v.lstrip('−-–﹣'))>=2: multi.append((q['id'],seg,v))
print('多位整数右端',len(multi),'分数',len(frac),'小数',len(dec))
print('\n--- 多位整数样本 ---')
for x in multi[:25]: print(' ',x[0],f'({x[1]}) 右端={x[2]}')
print('\n--- 小数样本 ---')
for x in dec[:15]: print(' ',x[0],f'({x[1]})')
db.close()
