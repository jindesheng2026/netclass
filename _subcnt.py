# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
SUB=u'₀₁₂₃₄₅₆₇₈₉'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    tot=0; per={}
    for f in ('stem','options','answer','analysis'):
        n=0
        for ch in SUB:
            n+=c.execute("select count(*) from questions where pickable=1 and %s like ?"%f,['%'+ch+'%']).fetchone()[0]
        per[f]=n
        print(f,n)
    ids=c.execute("select count(*) from questions where pickable=1 and (stem glob ? or options glob ?)",
        ['*['+SUB+']*','*['+SUB+']*']).fetchone()[0]
    print('题干或选项含下标字符',ids)
