# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1646495,1724428,2118188):
        r=c.execute('select stem,analysis from questions where id=?',[qid]).fetchone()
        print('==',qid); print(r[0]); print('ANL:',(r[1] or '(空)')[:400].replace('\n',' / '))
