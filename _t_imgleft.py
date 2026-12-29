# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.execute('PRAGMA busy_timeout=300000')
cond = ("instr(stem,'_x²_')>0 or instr(stem,'_x³_')>0 or instr(options,'_x²_')>0 "
        "or instr(answer,'_x²_')>0 or instr(analysis,'_x²_')>0")
for r in c.execute("select id,resource_id,stem,options,answer from questions where " + cond).fetchall():
    print(r[0], r[1])
    for i, s in ((2, r[2]), (3, r[3]), (4, r[4])):
        if s and (u'_x²_' in s or u'_x³_' in s):
            idx = s.find(u'_x²_')
            if idx < 0:
                idx = s.find(u'_x³_')
            print('   f%d ...%s...' % (i, s[max(0, idx - 40):idx + 40]))
