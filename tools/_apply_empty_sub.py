# -*- coding: utf-8 -*-
"""小题式子空：人工核定的 63 题出池"""
import sqlite3
IDS = [1007920, 1148763, 1155576, 1182273, 1190979, 1196612, 1197167, 1197195,
       1199288, 1205719, 1205764, 1207181, 1223010, 1223032, 1223098, 1224203,
       1226083, 1227358, 1227402, 1228499, 1228708, 1228752, 1232118, 1235301,
       1235345, 1283628, 1284282, 1288901, 1288968, 1291421, 1291862, 1292860,
       1295962, 1837603, 1838636, 1842432, 1844452, 1844592, 1844593, 1849823,
       1849903, 1850651, 1850652, 1850896, 1867287, 1877962, 1877965, 1877985,
       1877988, 1878190, 1884219, 1898015, 1910851, 1930976, 1945129, 1957102,
       1957126, 1962142, 1964062, 237834, 373347, 381773, 744505]
IDS = sorted(set(IDS))
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
n = 0
for i in IDS:
    cur = c.execute('update questions set pickable=0 where id=? and pickable=1', (i,))
    n += cur.rowcount
c.commit()
print('出池 %d 题（名单 %d 个，其余已不在池）' % (n, len(IDS)))
print('池内剩余', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('有效可出卷', c.execute('select count(*) from questions where pickable=1 and has_answer=1').fetchone()[0])
c.close()
