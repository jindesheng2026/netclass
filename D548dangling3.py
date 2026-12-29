# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MEDIA=os.path.join(ROOT,'data','media')
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,stem,options,analysis,images FROM questions WHERE pickable=1").fetchall()
B_clean=[]; B_stem=[]
for r in rows:
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    def refs(v):
        d={}
        for fn in re.findall(r'【IMG:([^】]+)】',v or ''):
            if fn not in imgs: d[fn]=None
        return set(d)
    rs=refs(r['stem']); ro=refs(r['options']); ra=refs(r['analysis'])
    allmiss=rs|ro|ra
    if not allmiss: continue
    miss_on_disk=set()
    for fn in allmiss:
        p=os.path.join(MEDIA,str(r['resource_id']),fn)
        if not os.path.exists(p): miss_on_disk.add(fn)
    if not miss_on_disk: continue
    if rs & miss_on_disk:
        B_stem.append((r['id'],r['resource_id'],sorted(miss_on_disk)))
    else:
        B_clean.append((r['id'],r['resource_id'],sorted(miss_on_disk)))
print('B层 可清(悬空引用仅在analysis/options, stem无缺图):',len(B_clean))
print('B层 stem含缺图引用(留档):',len(B_stem))
for x in B_clean[:15]: print('  C',x)
db.close()
