# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # #1052749 回滚：前段是真答案，切了会丢
    r=c.execute("select * from _asplit2_bak where id=1052749").fetchone()
    if r:
        cols=[d[0] for d in c.description]
        vals=[r[k] for k in cols]
        c.execute('update questions set answer=? where id=1052749',[r['answer']])
        print('回滚 #1052749 ->', r['answer'][:40].replace(chr(10),'~'))
    # #1171365 重切：前段含「16 题答案」
    r=c.execute("select id,answer from questions where id=1171365").fetchone()
    ans=r['answer']; a0=ans.find(u'【答案】')
    new=ans[a0+4:].strip()
    print('#1171365 新:',new[:60])
    c.execute('update questions set answer=? where id=1171365',[new])
    c.commit()
    print('done')
