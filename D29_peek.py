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
binL=re.compile(r'[0-9]?[xyzkab][+\-−﹣][0-9]?[xyzkab]')
def split_B(seg):
    u=[(m.start(),m.end()) for m in UNIT.finditer(seg)]
    if len(u)<2: return False
    return u[0][0]==0 and u[-1][1]==len(seg) and all(b[0]==a[1] for a,b in zip(u,u[1:]))

A=[]; MIX=[]
for q in db.execute("SELECT id,resource_id,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    blob='\n'.join(x or '' for x in (q['stem'],q['analysis'],q['answer']))
    for seg in par.findall(blob):
        if seg.count('=')<2 or not glue.search(seg) or sep.search(seg): continue
        if split_B(seg): continue
        if binL.search(seg):
            if re.search(r'[xyzkab]\s*=\s*[−–﹣-]?[0-9./]+\s*$',seg): MIX.append((q['id'],q['resource_id'],q['pickable'],seg))
            else: A.append((q['id'],q['resource_id'],q['pickable'],seg))
print('A',len(A),'在池',sum(1 for x in A if x[2]==1),' MIX',len(MIX),'在池',sum(1 for x in MIX if x[2]==1))
print('\n=== A 在池全部样本 ===')
for x in A:
    if x[2]==1: print(f"#{x[0]} rid{x[1]} ({x[3]})")
print('\n=== MIX 在池前 50 ===')
n=0
for x in MIX:
    if x[2]==1:
        print(f"#{x[0]} rid{x[1]} ({x[3]})"); n+=1
        if n>=50: break
db.close()
