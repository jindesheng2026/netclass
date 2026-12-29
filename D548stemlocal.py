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
stem_local=0; stem_local_q=set(); ana_local=0; ana_local_q=set()
cross=0; cross_q=set()
for r in rows:
    rid=str(r['resource_id'])
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    def miss(fn,v):
        return fn not in imgs
    stem_refs=re.findall(r'【IMG:([^】]+)】',r['stem'] or '')
    ana_refs=re.findall(r'【IMG:([^】]+)】',r['analysis'] or '')
    for fn in stem_refs:
        if fn in imgs: continue
        p=os.path.join(MEDIA,rid,fn)
        if os.path.exists(p): stem_local+=1; stem_local_q.add(r['id'])
        elif fn in idx: cross+=1; cross_q.add(r['id'])
    for fn in ana_refs:
        if fn in imgs: continue
        p=os.path.join(MEDIA,rid,fn)
        if os.path.exists(p): ana_local+=1; ana_local_q.add(r['id'])
print('stem引用 图在本rid(漏登记可补):',stem_local,'处 /',len(stem_local_q),'题')
print('ana引用 图在本rid:',ana_local,'处 /',len(ana_local_q),'题')
print('跨rid:',cross,'处 /',len(cross_q),'题')
db.close()
