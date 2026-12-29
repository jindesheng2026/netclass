# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MEDIA=os.path.join(ROOT,'data','media')
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,stem,analysis,images FROM questions WHERE pickable=1").fetchall()
for r in rows:
    rid=str(r['resource_id'])
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    for fn in re.findall(r'【IMG:([^】]+)】',r['stem'] or ''):
        if fn in imgs: continue
        p=os.path.join(MEDIA,rid,fn)
        if os.path.exists(p):
            print('#%d rid%s 缺登记图: %s'%(r['id'],rid,fn))
            print('  STEM:',repr((r['stem'] or '')[:100]))
            print('  images:',r['images'])
db.close()
