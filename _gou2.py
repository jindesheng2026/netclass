# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    for qid in (2143956,2144018):
        r=c.execute('select id,resource_id,seq,stem,analysis from questions where id=?',[qid]).fetchone()
        print('='*60); print(qid,r[1],r[2])
        print('[题干]',repr(r[3]))
        print('[解析]',repr(r[4]))
