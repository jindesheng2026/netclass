# -*- coding: utf-8 -*-
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
for rid in (733678, 733696, 735684):
    rows = cur.execute('select id,seq,qtype,substr(stem,1,60) s,has_answer,is_final from questions where resource_id=? order by seq', (rid,)).fetchall()
    print('=' * 80, rid, '题数', len(rows))
    print(' 编号范围', rows[0]['seq'], '→', rows[-1]['seq'], ' final=1 数', sum(1 for r in rows if r['is_final']))
    for r in rows[:3]:
        print('  ', r['seq'], r['qtype'], r['s'].replace('\n', ' '), '| ans', r['has_answer'], 'final', r['is_final'])
    print('   ...')
    for r in rows[-3:]:
        print('  ', r['seq'], r['qtype'], r['s'].replace('\n', ' '), '| ans', r['has_answer'], 'final', r['is_final'])
con.close()
