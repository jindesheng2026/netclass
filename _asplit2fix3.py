# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
CUTMK=re.compile(u'【解析】|【详解】|【解答】|【点睛】|【分析】|【小问')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("select answer from questions where id=1171365").fetchone()
    m=CUTMK.search(r[0])
    new=r[0][:m.start()].strip() if m else r[0]
    print('最终:',new)
    c.execute('update questions set answer=? where id=1171365',[new])
    c.commit()
    print('done')
