# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    q=c.execute('select id,resource_id,seq,qtype,answer,analysis from questions where id=1109131').fetchone()
    print('1109131',q[:3],q[3],'ans',q[4])
    print('analysis',(q[5] or '')[:300])
    for fn in ('p25942_010.png','p25942_011.png','p25942_015.png'):
        print(fn, os.path.exists(os.path.join(r'E:\jin\netclass\data\media\25942',fn)))
    print('在出池备份?',c.execute('select count(*) from _optmiss_out_bak where id=1109131').fetchone()[0])
    print('在回填备份?',c.execute('select count(*) from _optback_bak where id=1109131').fetchone()[0])
    print('同卷25942 各题引用:')
    for r in c.execute("select id,seq,qtype,options from questions where resource_id=25942 order by seq").fetchall():
        if 'p25942' in (r[3] or ''): print('  ',r[0],r[1],r[2],(r[3] or '')[:160])
