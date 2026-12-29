# -*- coding: utf-8 -*-
r"""options_dump.py —— 卷 26704 各题 options/images"""
import sqlite3
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
for r in c.execute("select id,seq,qtype,options,images,answer from questions where resource_id=26704 order by seq"):
    print('#%-8d seq%-2d %-7s ans=%-14s img=%s' % (r[0], r[1], r[2], (r[5] or '')[:14], r[4]))
    print('    opts:', (r[3] or '')[:180])
c.close()
