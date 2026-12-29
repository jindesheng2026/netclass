# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('internal_only 分布',c.execute('select internal_only,count(*) from resources group by internal_only').fetchall())
