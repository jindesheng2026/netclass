# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
from collections import Counter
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
binL=re.compile(r'[0-9]?[xyzkab][+\-−﹣][0-9]?[xyzkab]')
def split_B(seg):
    u=[(m.start(),m.end()) for m in UNIT.finditer(seg)]
    if len(u)<2: return False
    return u[0][0]==0 and u[-1][1]==len(seg) and all(b[0]==a[1] for a,b in zip(u,u[1:]))

# 粘连点：=右端 直接接 新左端；判断衔接字符类型
# 右端尾字母 或 新左端首字符为变量（非数字）→ 清晰；右端尾数字+新左端首数字 → 歧义
clear=re.compile(r'=[^\s=]*[xyzkab]\s*[xyzkab]\s*=|=[^\s=]*[xyzkab]\s*[+\-−﹣]?[xyzkab]\s*=')
amb=re.compile(r'=\s*[0-9.]+[0-9]\s*[0-9]?[xyzkab]\s*=')

buck={'clear':[], 'amb':[], 'other':[]}
for q in db.execute("SELECT id,resource_id,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    blob='\n'.join(x or '' for x in (q['stem'],q['analysis'],q['answer']))
    for seg in par.findall(blob):
        if seg.count('=')<2 or not glue.search(seg) or sep.search(seg): continue
        if split_B(seg): continue
        if not binL.search(seg) and not re.search(r'[xyzkab]\s*=\s*[−–﹣-]?[0-9./]+\s*$',seg):
            buck['other'].append((q['id'],q['pickable'],seg)); continue
        # 找粘连点衔接
        m=re.search(r'=\s*([0-9.]*[xyzkab]?)\s*([0-9]?[xyzkab])\s*=',seg)
        if not m: buck['other'].append((q['id'],q['pickable'],seg)); continue
        rt=m.group(1)[-1] if m.group(1) else ''
        lt=m.group(2)[0]
        if rt.isalpha() or lt.isalpha(): buck['clear'].append((q['id'],q['pickable'],seg))
        else: buck['amb'].append((q['id'],q['pickable'],seg))
for k,v in buck.items():
    print(k,'段',len(v),'在池',sum(1 for x in v if x[1]==1),'题',len(set(x[0] for x in v)))
print('\n--- clear 在池样本 ---')
for x in buck['clear']:
    if x[1]==1: print(f"#{x[0]} ({x[2]})")
db.close()
