# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MEDIA=os.path.join(ROOT,'data','media')
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,stem,options,analysis,images FROM questions WHERE pickable=1").fetchall()
B=[]; A=[]
for r in rows:
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    refs=re.findall(r'【IMG:([^】]+)】',(r['stem'] or '')+(r['options'] or '')+(r['analysis'] or ''))
    refset=set(refs); miss=refset-imgs
    if not miss: continue
    missing_on_disk=[]; on_disk=[]
    for fn in miss:
        p=os.path.join(MEDIA,str(r['resource_id']),fn)
        (on_disk if os.path.exists(p) else missing_on_disk).append(fn)
    if missing_on_disk: B.append((r['id'],r['resource_id'],sorted(missing_on_disk)))
    if on_disk: A.append((r['id'],r['resource_id'],sorted(on_disk)))
print('B层 磁盘不存在(纯失效引用):',len(B))
print('A层 图仍在磁盘:',len(A))
for x in B[:10]: print('  B',x)
db.close()
