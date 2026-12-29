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
# B 单元：单变量=常数/分数/小数
unitB=re.compile(r'([xyzkabcr])\s*=\s*(−?[0-9]+(?:\.[0-9]+)?(?:/[0-9]+)?)')

def split_B(seg):
    units=[(m.start(),m.end(),m.group(0)) for m in unitB.finditer(seg)]
    if len(units)<2: return None
    # 覆盖校验：段首到尾无残片
    if units[0][0]!=0 or units[-1][1]!=len(seg): return None
    for a,b in zip(units,units[1:]):
        if b[0]!=a[1]: return None  # 单元间有残片
    return '；'.join(u[2] for u in units)

rows=[]
for q in db.execute("SELECT id,resource_id,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    blob='\n'.join(x or '' for x in (q['stem'],q['analysis'],q['answer']))
    segs=[s for s in par.findall(blob) if s.count('=')>=2 and glue.search(s) and not sep.search(s)]
    if not segs: continue
    # 仅 B：段内全是 变量=常数 粘连
    bseg=[s for s in segs if re.search(r'[xyzkab]\s*=\s*[−-]?[0-9./]+\s*[xyzkab]\s*=',s)]
    if not bseg: continue
    rows.append((q['id'],q['resource_id'],q['pickable'],bseg))

ok=fail=0
print('B 候选题',len(rows),'在池',sum(1 for r in rows if r[2]==1))
print('\n--- B 切分 dry-run 抽样（在池前25） ---')
n=0
for rid_,res,pc,bseg in rows:
    if pc!=1: continue
    seg=bseg[0]
    r=split_B(seg)
    if r: ok+=1; tag='OK'
    else: fail+=1; tag='XX'
    if n<25:
        print(f"{tag} #{rid_} rid{res}  ({seg})  =>  ({r})")
    n+=1
print(f'\n在池抽样 ok={ok} fail={fail}')
db.close()
