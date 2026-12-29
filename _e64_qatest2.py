# -*- coding: utf-8 -*-
"""D436 Q23 复测：5 报题 + 相邻序号修复是否生效"""
import sqlite3
import sys
sys.path.insert(0, r"E:\jin\netclass")
import qa

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.execute('PRAGMA busy_timeout=900000')
con.row_factory = sqlite3.Row
for qid in (1912283, 1931523, 1912894, 1913027, 1918715, 445939, 1044089, 1735042):
    r = con.execute('select * from questions where id=?', (qid,)).fetchone()
    print('#%s' % qid, qa.check_q(dict(r)) or '无命中')
# 造一个干净题验证不误伤
fake = {'id': 1, 'resource_id': 1, 'seq': 1, 'qtype': 'fill',
        'stem': u'已知 x1、x2 是方程 x\u00b2-4x+1=0 的两个根，则 x1+x2=________．',
        'answer': u'4', 'analysis': u'', 'options': u'[]'}
print('干净题', qa.check_q(fake) or '无命中')
