# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
ids=[1079981,1474685,1634684,1735830,1735854,1753730,2143956,2144018]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    for qid in ids:
        a=c.execute('select analysis from questions where id=?',[qid]).fetchone()[0] or ''
        for m in re.finditer(u'a²\\+b²[＝=]52',a):
            s=max(0,m.start()-160); print(qid,'>>>',repr(a[s:m.end()+120]))
            print('-'*50)
