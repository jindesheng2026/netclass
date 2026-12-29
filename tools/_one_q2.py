# -*- coding: utf-8 -*-
import sqlite3, os
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
q = con.execute('SELECT * FROM questions WHERE id=1842233').fetchone()
if q:
    r = con.execute('SELECT id, name, path, question_count FROM resources WHERE id=?', (q['resource_id'],)).fetchone()
    print('卷', q['resource_id'], r['name'] if r else '')
    print('路径', r['path'] if r else '')
    print('seq', q['seq'], '题型', q['qtype'], 'pickable', q['pickable'], '卷题量', r['question_count'] if r else '')
    for f in ('stem', 'options', 'answer', 'analysis'):
        v = q[f] or ''
        print('\n[%s] len=%d' % (f, len(v)))
        print(v[:600].replace('\n', ' ⏎ '))
else:
    print('没有这题')
