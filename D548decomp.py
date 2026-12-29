# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json,collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MEDIA=os.path.join(ROOT,'data','media')
idx=collections.defaultdict(list)
for rid in os.listdir(MEDIA):
    d=os.path.join(MEDIA,rid)
    if not os.path.isdir(d): continue
    for fn in os.listdir(d): idx[fn].append(rid)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,stem,options,analysis,images FROM questions WHERE pickable=1").fetchall()
miss_local=0; miss_local_q=set(); miss_cross=0; miss_cross_q=set(); gone=0; gone_q=set()
for r in rows:
    rid=str(r['resource_id'])
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    miss={}
    for v in (r['stem'],r['options'],r['analysis']):
        for fn in re.findall(r'【IMG:([^】]+)】',v or ''):
            if fn not in imgs: miss[fn]=1
    for fn in miss:
        here=os.path.exists(os.path.join(MEDIA,rid,fn))
        if here:
            miss_local+=1; miss_local_q.add(r['id'])
        elif fn in idx:
            miss_cross+=1; miss_cross_q.add(r['id'])
        else:
            gone+=1; gone_q.add(r['id'])
print('图在本rid(漏登记):',miss_local,'处 /',len(miss_local_q),'题')
print('图在他rid(跨rid错挂):',miss_cross,'处 /',len(miss_cross_q),'题')
print('全库不存在(死链):',gone,'处 /',len(gone_q),'题')
db.close()
