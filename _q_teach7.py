# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (928930,2096628,1795767,1106314):
        r=c.execute("select id,qtype,options,answer,substr(stem,-120) from questions where id=?",[qid]).fetchone()
        print(qid,r[1],'OPT:',(r[2] or '')[:120],'| ANS:',(r[3] or '')[:30])
        print('   尾:',(r[4] or '').replace('\n','⏎'))
