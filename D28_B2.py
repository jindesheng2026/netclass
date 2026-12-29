# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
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
UNIT=re.compile(r'([xyzkabcr])\s*=\s*[−–﹣-]?[0-9]+(?:\.[0-9]+)?(?:/[0-9]+)?')
# 二元式左端信号：系数变量 ± 变量
binL=re.compile(r'[0-9]?[xyzkab][+\-−﹣][0-9]?[xyzkab]')

def split_B(seg):
    units=[(m.start(),m.end(),m.group(0)) for m in UNIT.finditer(seg)]
    if len(units)<2: return None
    if units[0][0]!=0 or units[-1][1]!=len(seg): return None
    for a,b in zip(units,units[1:]):
        if b[0]!=a[1]: return None
    return '；'.join(u[2] for u in units)

pool={'pure':[], 'mix':[], 'reject':[]}
for q in db.execute("SELECT id,resource_id,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    blob='\n'.join(x or '' for x in (q['stem'],q['analysis'],q['answer']))
    segs=[s for s in par.findall(blob) if s.count('=')>=2 and glue.search(s) and not sep.search(s)]
    if not segs: continue
    for seg in segs:
        r=split_B(seg)
        if r: pool['pure'].append((q['id'],q['resource_id'],q['pickable'],seg,r))
        elif binL.search(seg): pool['mix'].append((q['id'],q['resource_id'],q['pickable'],seg))
        else: pool['reject'].append((q['id'],q['resource_id'],q['pickable'],seg))

for k,v in pool.items():
    p=sum(1 for x in v if x[2]==1)
    print(f"{k}: 题/段 {len(v)} 在池 {p}")
print('\n--- pure 抽样核验（在池前20） ---')
n=0
for x in pool['pure']:
    if x[2]==1:
        print(f"#{x[0]} ({x[3]}) => ({x[4]})"); n+=1
        if n>=20: break
print('\n--- reject 抽样 ---')
for x in pool['reject'][:15]: print(f"#{x[0]} ({x[3]})")
db.close()
