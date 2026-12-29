# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=os.path.join(ROOT,'data','media')
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
rows=c.execute("SELECT id,resource_id,images FROM questions WHERE images IS NOT NULL AND images<>''").fetchall()
tot=0; hit=0; miss=0; miss_ex=[]; rid_dirs=set()
for r in rows:
    for fn in re.findall(r'([^\s"\[\],]+?\.png)',r['images'] or ''):
        tot+=1
        p=os.path.join(MED,str(r['resource_id']),fn)
        if os.path.exists(p): hit+=1; continue
        p2=os.path.join(MED,fn)
        if os.path.exists(p2): hit+=1; continue
        miss+=1
        if len(miss_ex)<15: miss_ex.append((r['resource_id'],fn))
print('引用图总数',tot,'命中',hit,'未命中',miss)
for x in miss_ex: print('MISS',x)
# media 目录抽样
print('media 顶层目录数',len(os.listdir(MED)))
c.close()
