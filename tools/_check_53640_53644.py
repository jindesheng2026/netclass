# -*- coding: utf-8 -*-
"""核对 53640（答案卷）与 53644（计算1000题-初一）是否同源"""
import sqlite3

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

for rid in (53640, 53644):
    r = con.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    d = dict(r)
    print('=== 卷', rid)
    for k in ('name', 'path', 'subject', 'grade', 'ext', 'parse_status', 'question_count',
              'answer_count', 'text_len', 'stage', 'edition', 'unit', 'is_exam'):
        print('   %-14s %s' % (k, d.get(k)))
    n = con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
    pick = con.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND pickable=1", (rid,)).fetchone()[0]
    print('   题数 %d  在池 %d' % (n, pick))

print('\n=== 53640 前 12 条 ===')
for q in con.execute('SELECT id,seq,qtype,stem,answer,analysis,pickable FROM questions WHERE resource_id=53640 ORDER BY seq LIMIT 12'):
    print(' seq%-4s %-8s p%d' % (q['seq'], q['qtype'], q['pickable']))
    print('   Q:', (q['stem'] or '')[:80].replace('\n', ' / '))
    print('   A:', (q['answer'] or '')[:60].replace('\n', ' / '))

print('\n=== 53644 前 12 条 ===')
for q in con.execute('SELECT id,seq,qtype,stem,answer,analysis,pickable FROM questions WHERE resource_id=53644 ORDER BY seq LIMIT 12'):
    print(' seq%-4s %-8s p%d' % (q['seq'], q['qtype'], q['pickable']))
    print('   Q:', (q['stem'] or '')[:80].replace('\n', ' / '))
    print('   A:', (q['answer'] or '')[:60].replace('\n', ' / '))
