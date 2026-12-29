# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1253125,91458,541250,1109131):
        r=c.execute('select seq,options,images from questions where id=?',[qid]).fetchone()
        print(qid,'seq',r[0])
        print('  options',r[1])
        print('  images',r[2])
