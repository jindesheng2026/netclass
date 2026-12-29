# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1854380,1850894,2076166,1867762,2105787):
        t=tuple(c.execute('select id,stem,options,answer,analysis from questions where id=?',[qid]).fetchone())
        print('='*70); print('#',t[0]); print('STEM:'); print(t[1]); print('ANS:',repr(t[3])); print('ANL:',(t[4] or '')[:200])
