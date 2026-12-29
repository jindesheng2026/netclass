# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, glob, random
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, app

# 卷级公式标记文件
flagdir=os.path.join(ROOT,'data','flag_formula')
formula_rids={}
if os.path.isdir(flagdir):
    for f in os.listdir(flagdir):
        try: formula_rids[f]=open(os.path.join(flagdir,f)).read(1)=='1'
        except: pass
print('flag_formula 卷数',len(formula_rids),'公式卷',sum(formula_rids.values()))

db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 在池题，随机抽公式卷
rids=[r['resource_id'] for r in db.execute(
    "SELECT DISTINCT resource_id FROM questions WHERE pickable=1 AND images<>'[]'")]
fr=[x for x in rids if formula_rids.get(str(x))]
print('在池有图卷',len(rids),'其中公式卷',len(fr))
random.seed(7); sample=random.sample(fr, min(60,len(fr)))

import collections
cur=collections.Counter(); alt=collections.Counter()
bxh=collections.Counter()
n_img=0
def bucket(e):
    if e<0.9: return '0.85-0.9'
    if e<1.1: return '0.9-1.1'
    if e<1.3: return '1.1-1.3'
    if e<1.6: return '1.3-1.6'
    return '>1.6'
for rid in sample:
    rows=db.execute("SELECT images FROM questions WHERE resource_id=? AND images<>'[]'",(rid,)).fetchall()
    names=set()
    for r in rows:
        try:
            for n in json.loads(r['images']): names.add(n)
        except: pass
    for n in names:
        if not app._wmf_is_formula(rid,n): continue
        bx=app._wmf_size(rid,n)
        if not bx or bx[1]<=0: continue
        h=bx[1]
        e612=min(3.2,max(0.85,h*0.0483))
        e254=min(3.2,max(1.25,h*1.33/15.0))
        cur[bucket(e612)]+=1; alt[bucket(e254)]+=1; bxh[h]+=1; n_img+=1
print('抽样 wmf 公式图',n_img)
print('外框高分布(px):',dict(sorted(bxh.items())))
print('D612 当前 em 档:',dict(cur))
print('D254 口径 em 档:',dict(alt))
db.close()
