# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute('select stem,options,answer from questions where id=?',[2158802]).fetchone()
    print('STEM:',r[0][:300])
    print('OPT:',r[1]); print('ANS:',r[2])
