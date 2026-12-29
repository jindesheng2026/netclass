# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('pickable=1 总:',c.execute("select count(*) from questions where pickable=1").fetchone()[0])
    print('pickable=1 且卷 internal_only=0:',c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and coalesce(r.internal_only,0)=0").fetchone()[0])
    print('pickable=1 且卷 internal_only=1:',c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.internal_only=1").fetchone()[0])
    print('总题:',c.execute("select count(*) from questions").fetchone()[0])
    print('resources:',c.execute("select count(*) from resources").fetchone()[0])
