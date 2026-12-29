# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
import db, imgkind
from PIL import Image
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.images,r.name,r.subject,r.grade
                      from questions q join resources r on r.id=q.resource_id
                      where q.id in (1696740,1780250,1706434,1706450)""").fetchall()
for r in rows:
    print('=== %d rid%d seq%d %s | %s' % (r[0],r[1],r[2],r[3],r[6][:40]))
    print('   STEM:',(r[4] or '')[:200].replace('\n','⏎'))
    print('   IMGS:',r[5])
    import json
    try: lst=json.loads(r[5] or '[]')
    except: lst=[]
    for fn in lst:
        p=os.path.join(r'E:\jin\netclass\data\media',str(r[1]),fn)
        if os.path.exists(p):
            try:
                im=Image.open(p); w,h=im.size
            except Exception as e: w,h=('ERR',str(e)[:30])
            print('     %-24s %sx%s %d字节 kind=%s' % (fn,w,h,os.path.getsize(p),imgkind.kind(p)))
        else:
            print('     %-24s MISSING' % fn)
