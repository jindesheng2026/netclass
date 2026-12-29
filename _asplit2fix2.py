# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.row_factory=db.sqlite3.Row if hasattr(db,'sqlite3') else None
    r=c.execute("select answer from _asplit2_bak where id=1052749").fetchone()
    if r:
        c.execute('update questions set answer=? where id=1052749',[r[0]])
        print('回滚 #1052749 ->', r[0][:50].replace(chr(10),'~'))
    r=c.execute("select answer from questions where id=1171365").fetchone()
    a0=r[0].find(u'【答案】'); new=r[0][a0+4:].strip()
    print('#1171365 新:',new[:70].replace(chr(10),'~'))
    c.execute('update questions set answer=? where id=1171365',[new])
    c.commit()
    print('done')
