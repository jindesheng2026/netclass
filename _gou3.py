# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    for qid in (2143956,2144018,1079981,1474685,1634684,1735830,1735854,1753730):
        r=c.execute('select id,seq,qtype,options,answer,pickable,images from questions where id=?',[qid]).fetchone()
        print(r[0],'seq=%s'%r[1],r[2],'pk=%s'%r[5],'答=%r'%(r[4],))
        print('   选项:',r[3])
        print('   图:',r[6])
