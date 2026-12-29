# -*- coding: utf-8 -*-
r"""peek738216.py —— 打印待修题的完整字段"""
import sqlite3
DB = r'E:\jin\netclass\data\app.db'
IDS = [1959144, 1959147, 1959148, 1959153, 1959160, 1959162, 1959163, 1959167]
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
for qid in IDS:
    r = c.execute("select * from questions where id=?", (qid,)).fetchone()
    print('\n' + '=' * 70)
    print('#%d seq%d qtype=%s pk=%s' % (qid, r['seq'], r['qtype'], r['pickable']))
    print('--- stem ---')
    print(r['stem'])
    print('--- options ---')
    print(r['options'])
    print('--- answer ---')
    print(r['answer'])
    print('--- analysis(前300) ---')
    print((r['analysis'] or '')[:300])
    print('--- images ---', r['images'])
c.close()
