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
rows=db.execute("SELECT id,resource_id,analysis,images FROM questions WHERE pickable=1").fetchall()
for r in rows:
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    miss=[fn for fn in re.findall(r'【IMG:([^】]+)】',r['analysis'] or '') if fn not in imgs and fn not in idx]
    if miss:
        print('#%d rid%s'%(r['id'],r['resource_id']),'dead=',miss)
        print(' ANA:',repr(r['analysis']))
db.close()
