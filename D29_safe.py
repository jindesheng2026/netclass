# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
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
VAR='xyzkabcr'
# 方程2 单变量锚点：前一字符为数字/右括号（方程1右端结束），排除二元式内变量与乘积
anchor=re.compile(r'(?<=[0-9)）])([%s])\s*='%VAR)
binL=re.compile(r'[0-9]?[%s][+\-−﹣][0-9]?[%s]'%(VAR,VAR))

def split_safe(seg):
    # 找方程2 单变量锚点（非首字符）
    ms=[m for m in anchor.finditer(seg) if m.start()>0]
    if len(ms)!=1: return None
    a=ms[0]
    # 方程1 须含二元加减式；锚点前为方程1右端
    head=seg[:a.start()]
    if '=' not in head or not binL.search(head): return None
    # 方程2 右端为常数/分数/变量
    r2=seg[a.end():]
    if not re.match(r'[−–﹣-]?[0-9./%s]+'%VAR,r2): return None
    e1=head; e2=seg[a.start():]
    return e1+'；'+e2

truth=[
 ('−3k+b=0b=4','−3k+b=0；b=4'),
 ('4k+b=0b=−6','4k+b=0；b=−6'),
 ('100a+k=0k=5','100a+k=0；k=5'),
 ('k+a=4a=−3','k+a=4；a=−3'),
 ('3k+b=2b=−1','3k+b=2；b=−1'),
 ('50k+b=600b=700','50k+b=600；b=700'),
 ('100k+b=20b=30','100k+b=20；b=30'),
 ('7k+b=8b=6','7k+b=8；b=6'),
 ('a+b=10ab=22',None),       # 乘积排除
 ('3k+b=56k+b=3',None),      # 数字歧义排除
 ('2x−3y=4y=4x+2',None),    # 方程2 右端带变量
]
ok=0
for src,exp in truth:
    got=split_safe(src)
    good=(got==exp)
    ok+=good
    print(('OK ' if good else 'XX '),f'({src}) 得=({got}) 真={exp}')
print(f'\n真值 {ok}/{len(truth)}')

# 全库安全子集摸底
safe=[]
for q in db.execute("SELECT id,resource_id,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    for fld in ('stem','analysis','answer'):
        for seg in par.findall(q[fld] or ''):
            if seg.count('=')<2 or not glue.search(seg) or sep.search(seg): continue
            r=split_safe(seg)
            if r: safe.append((q['id'],q['resource_id'],q['pickable'],fld,seg,r))
print('\n安全子集段',len(safe),'题',len(set(x[0] for x in safe)),'在池段',sum(1 for x in safe if x[2]==1),'在池题',len(set(x[0] for x in safe if x[2]==1)))
from collections import Counter
print('字段',Counter(x[3] for x in safe if x[2]==1))
db.close()
