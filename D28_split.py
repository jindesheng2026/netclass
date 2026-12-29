# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
from collections import Counter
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
# 解块单元：单变量 = 常数/分数
unitB=re.compile(r'^\s*[xyzkabcr]\s*=\s*[−-]?[0-9./]+\s*$')
# 左端二元式信号：数字系数×变量 或 两项变量
varterm=re.compile(r'[0-9]?[xyzkab]|[xyzkab]')

def bucket(seg):
    eqs=seg.split('=')
    # B 解块：按粘连点无法可靠拆，改看右端是否全常数
    if re.search(r'[xyzkab]\s*=\s*[−-]?[0-9./]+\s*[xyzkab]\s*=',seg):
        return 'B'
    if re.search(r'[0-9]?[xyzkab][+\-−﹣][0-9]?[xyzkab]\s*=',seg):
        return 'A'
    return 'C'

rows=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    blob='\n'.join(x or '' for x in (q['stem'],q['analysis'],q['answer']))
    segs=[s for s in par.findall(blob) if s.count('=')>=2 and glue.search(s) and not sep.search(s)]
    if not segs: continue
    bk=Counter(bucket(s) for s in segs)
    rows.append((q['id'],q['resource_id'],q['qtype'],q['pickable'],bk.most_common(1)[0][0],segs))

bc=Counter(r[4] for r in rows)
print('候选',len(rows),'桶',dict(bc))
print('在池',sum(1 for r in rows if r[3]==1),'在池分桶',dict(Counter(r[4] for r in rows if r[3]==1)))
rc=Counter(r[1] for r in rows)
print('rid735246 召回',sum(1 for r in rows if r[1]==735246))
for tag in ('A','B','C'):
    print(f'\n=== 桶{tag} 在池样本 ===')
    n=0
    for r in rows:
        if r[3]==1 and r[4]==tag:
            print(f"#{r[0]} rid{r[1]} {r[2]}  {r[5][0]}")
            n+=1
            if n>=12: break
db.close()
