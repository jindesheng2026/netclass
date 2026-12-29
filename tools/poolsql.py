# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('池内可出卷题:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('Q 档卷数:', c.execute("select count(*) from pool_block where reason like 'qc:%' and coalesce(active,1)=1").fetchone()[0])
for r in c.execute("select reason, count(*) from pool_block where reason like 'qc:%' group by reason"):
    print('  ', r[0], r[1])
c.close()
