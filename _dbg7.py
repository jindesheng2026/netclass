# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for q in (2169382,1678120,1778636,1778955,1786024,2112127):
        st=c.execute("select stem from questions where id=?",[q]).fetchone()[0]
        rows=[l for l in st.split('\n') if l.count('|')>=2]
        print('='*80)
        print('#'+str(q),'rows',len(rows))
        for r in rows[:4]: print('   ',repr(r[:200]))
