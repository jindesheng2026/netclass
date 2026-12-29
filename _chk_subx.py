# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1255674,1254487,1046596,2158802,1082738):
        print(qid, c.execute('select options from questions where id=?',[qid]).fetchone()[0][:170])
