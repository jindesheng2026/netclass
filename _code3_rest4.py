# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for r in c.execute("select id,resource_id,seq,qtype,answer,length(answer),has_answer from questions "
                       "where pickable=1 and answer like '#%'"):
        print('#%s rid%s seq%s %s len=%s hasans=%s %r' % (r[0], r[1], r[2], r[3], r[5], r[6], (r[4] or '')[:40]))
    print('\nanswer 含 # 但不以 # 开头的（了解规模）:', c.execute("select count(*) from questions where pickable=1 and answer like '%#%'").fetchone()[0])
