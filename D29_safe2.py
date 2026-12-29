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
anchor=re.compile(r'(?<=[0-9)）])([%s])\s*='%VAR)
binL=re.compile(r'[0-9]?[%s][+\-−﹣][0-9]?[%s]'%(VAR,VAR))
def split_safe(seg):
    ms=[m for m in anchor.finditer(seg) if m.start()>0]
    if len(ms)!=1: return None
    a=ms[0]; head=seg[:a.start()]
    if '=' not in head or not binL.search(head): return None
    r2=seg[a.end():]
    if not re.match(r'[−–﹣-]?[0-9./%s]+'%VAR,r2): return None
    return head+'；'+seg[a.start():]

safe=[]
for q in db.execute("SELECT id,resource_id,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    for fld in ('stem','analysis','answer'):
        for seg in par.findall(q[fld] or ''):
            if seg.count('=')<2 or not glue.search(seg) or sep.search(seg): continue
            r=split_safe(seg)
            if r and q['pickable']==1: safe.append((q['id'],q['resource_id'],fld,seg,r))
print('在池安全段',len(safe))
for x in safe:
    print(f"#{x[0]} {x[2]} ({x[3]}) => ({x[4]})")
db.close()
