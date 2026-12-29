# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('卷 737041 全部题：')
    for r in c.execute('select id,seq,qtype,substr(replace(stem,char(10)," / "),1,95),substr(answer,1,30),pickable from questions where resource_id=737041 order by seq').fetchall():
        print(r[0],'seq=%s'%r[1],r[2],'pk=%s'%r[5])
        print('    ',r[3])
        print('    答:',r[4])
