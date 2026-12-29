# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
PAIRS=[
 (u'a²+b²＝1.52+22＝6.25', u'a²+b²＝1.5²+2²＝6.25'),
 (u'c²＝32＝9', u'c²＝3²＝9'),
 (u'a²+b²＝52+122＝169', u'a²+b²＝5²+12²＝169'),
 (u'c²＝132＝169', u'c²＝13²＝169'),
 (u'a²+b²＝32+42＝25', u'a²+b²＝3²+4²＝25'),
 (u'c²＝52＝25', u'c²＝5²＝25'),
 (u'a²+b²＝72+242＝625', u'a²+b²＝7²+24²＝625'),
 (u'c²＝252＝625', u'c²＝25²＝625'),
]
ids=[2143956,2144018,1079981,1474685,1634684,1735830,1735854,1753730]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('drop table if exists _sq_bak')
    c.execute('create table _sq_bak as select id,resource_id,seq,analysis from questions where id in (%s)'%(','.join(map(str,ids))))
    n=0
    for qid in ids:
        a=c.execute('select analysis from questions where id=?',[qid]).fetchone()[0] or ''
        b=a
        for k,v in PAIRS: b=b.replace(k,v)
        b=b.replace(u'a²+b²＝52',u'a²+b²＝25').replace(u'a²+b²=52',u'a²+b²=25')
        if b!=a:
            c.execute('update questions set analysis=? where id=?',[b,qid]); n+=1
    c.commit()
    print('已修',n,'条')
    print(c.execute('select analysis from questions where id=2143956').fetchone()[0])
    print('----')
    print(c.execute('select analysis from questions where id=1079981').fetchone()[0][300:520])
