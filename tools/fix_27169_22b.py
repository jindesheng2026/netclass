# -*- coding: utf-8 -*-
r"""fix_27169_22b.py —— 去掉尾部多余右括号"""
import sqlite3
DB = r'E:\jin\netclass\data\app.db'
QID = 1287626
c = sqlite3.connect(DB)
s = c.execute("select stem from questions where id=?", (QID,)).fetchone()[0]
print('修复前尾:', repr(s[-40:]))
if s.rstrip().endswith('】）'):
    s = s.rstrip()[:-1].rstrip()
    c.execute("update questions set stem=? where id=?", (s, QID))
    c.commit()
    print('修复后尾:', repr(s[-40:]))
else:
    print('尾部形态不符，未改')
c.close()
