# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections,csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
gt={x[0] for x in db.execute('SELECT qid FROM golden_truth')}
mb={x[0] for x in db.execute('SELECT qid FROM manual_block')}
ans={x[0] for x in db.execute('SELECT question_id FROM answers')}
EX={1203066,1202862,1048129,143400,807060}
LET=re.compile(r'故选[：:]\s*([A-D])')
def norm(a):
    if not a: return ''
    m=re.match(r'^([A-D])\b',a.strip())
    return m.group(1) if m else ''
single=[];multi=[]
for r in db.execute("SELECT id,resource_id,answer,analysis FROM questions WHERE qtype='choice' AND pickable=1"):
    qid,rid,answer,ana=r
    if qid in gt or qid in mb or qid in ans or qid in EX: continue
    a=norm(answer)
    if not a: continue
    gs=LET.findall(ana or '')
    if not gs: continue
    if gs[0]!=a:
        (single if len(gs)==1 else multi).append((qid,rid,a,gs[0],len(ana or '')))
print('单故选不符:',len(single),' 多故选首不符:',len(multi))
# 正本可达性
rids={x[1] for x in single+multi}
paths={}
for rid in rids:
    p=db.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    paths[rid]=p[0] if p else None
exist=sum(1 for rid,p in paths.items() if p and os.path.exists(p))
print('rid 正本存在:',exist,'/',len(rids))
os.makedirs(r'scratch\D578',exist_ok=True)
with open(r'scratch\D578\single.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['qid','rid','answer','first_pick','ana_len','path_exists'])
    for qid,rid,a,g,L in single:
        w.writerow([qid,rid,a,g,L,bool(paths.get(rid) and os.path.exists(paths[rid]))])
with open(r'scratch\D578\multi.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['qid','rid','answer','first_pick','ana_len','path_exists'])
    for qid,rid,a,g,L in multi:
        w.writerow([qid,rid,a,g,L,bool(paths.get(rid) and os.path.exists(paths[rid]))])
print('CSV 写出 scratch/D578/')
db.close()
