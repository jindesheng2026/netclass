# -*- coding: utf-8 -*-
import sqlite3, os
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
for rid in (31753, 58366, 728558):
    v = c.execute("SELECT id,path,name,ext FROM resources WHERE id=?", (rid,)).fetchone()
    print('\nrid=%d\n  path=%r\n  name=%r' % (rid, v['path'], v['name']))
    cand = [os.path.join(v['path'], v['name']), v['path'], os.path.join(v['path'].rstrip('\\/'), v['name'])]
    for x in cand:
        print('   %s -> %s' % (x[:95], os.path.exists(x)))
c.close()
