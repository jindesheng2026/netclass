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
by={'stem':0,'options':0,'analysis':0}; qstem=set(); allq=set()
for r in rows:
    rid=str(r['resource_id'])
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    fields={'stem':r['stem'],'options':r['options'],'analysis':r['analysis']}
    dead=set()
    for fld,v in fields.items():
        for fn in re.findall(r'【IMG:([^】]+)】',v or ''):
            if fn not in imgs and fn not in idx:
                dead.add(fn); by[fld]+=1
    if dead:
        allq.add(r['id'])
        if re.search(r'【IMG:([^】]+)】',r['stem'] or ''): qstem.add(r['id'])
print('死链按字段:',by)
print('死链总题:',len(allq),' 其中stem含死链:',len(qstem))
db.close()
