# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1854447,2138309,1910708,2149550,2105787):
        t=tuple(c.execute('select id,resource_id,seq,answer,analysis from questions where id=?',[qid]).fetchone())
        print('='*66); print('#',t[0],'卷',t[1],'seq',t[2]); print('ANS:',repr(t[3])); print('ANL:',(t[4] or '')[:160])
