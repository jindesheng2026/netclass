# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,r.name,r.ext,r.path from questions q join resources r on r.id=q.resource_id where q.id=?",[2127121]).fetchone()
    print('rid%d seq%s %s | %s | pk=%s'%(r[1],r[2],r[3],r[10],r[9]))
    print('path:',r[12])
    print('题干[%d]:'%len(r[4] or ''), (r[4] or '').replace(chr(10),'~'))
    print('选项[%d]:'%(len(r[5] or '')), r[5])
    print('答案:', r[6])
    print('解析[%d]:'%(len(r[7] or '')), (r[7] or '')[:300].replace(chr(10),'~'))
    print('images:', r[8])
