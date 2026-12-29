# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0,r'E:\jin\netclass')
import db
from PIL import Image
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (203286,170335,218539,176400,285358,177508,89591,78468):
        r=c.execute("select resource_id,images,stem from questions where id=?",[qid]).fetchone()
        rid=r[0]
        lst=json.loads(r[1] or '[]')
        print(qid,'rid',rid,'imgs',len(lst),'stem_imgs',(r[2] or '').count('【IMG'))
        for fn in lst:
            p=os.path.join(r'E:\jin\netclass\data\media',str(rid),fn)
            if os.path.exists(p):
                try: w,h=Image.open(p).size
                except: w,h=('X','X')
                print('   ',fn,w,'x',h,'ratio %.2f' % (w/float(h) if isinstance(w,int) and h else 0))
