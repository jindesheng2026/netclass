# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1289639,):
        r = c.execute('select analysis from questions where id=?', (qid,)).fetchone()
        old = r[0]
        new = old.replace(u'√((8)^(2)+(6)^(2))', u'√(8²+6²)')
        if old != new:
            c.execute('update questions set analysis=? where id=?', (new, qid))
            print('#%d 已改' % qid)
        else:
            print('#%d 未变' % qid)
    c.commit()
    print(c.execute('select analysis from questions where id=1289639').fetchone()[0][:160])
