# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
SUB={u'L1':u'L₁',u'L2':u'L₂',u'L3':u'L₃'}
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    c.execute('drop table if exists _exp2L_bak')
    c.execute('create table _exp2L_bak as select * from questions where id=1888004')
    r=c.execute('select stem,answer,analysis,options from questions where id=1888004').fetchone()
    def fx(s):
        s=s or ''
        for k,v in SUB.items(): s=s.replace(k,v)
        return s
    c.execute('update questions set stem=?,answer=?,analysis=?,options=? where id=1888004',
              [fx(r[0]),fx(r[1]),fx(r[2]),fx(r[3])])
    c.commit()
    print('题干 ->',repr(c.execute('select substr(stem,1,110) from questions where id=1888004').fetchone()[0]))
    print('答案 ->',repr(c.execute('select answer from questions where id=1888004').fetchone()[0]))
    print('全库池内',c.execute('select sum(pickable) from questions').fetchone()[0])
