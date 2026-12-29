# -*- coding: utf-8 -*-
import sqlite3, os
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
for rid in (739851, 740784, 740844):
    r = c.execute('select id,name,parse_status,question_count,answer_count,quality,parse_msg from resources where id=?', (rid,)).fetchone()
    n = c.execute('select count(*) from questions where resource_id=?', (rid,)).fetchone()[0]
    na = c.execute('select count(*) from questions where resource_id=? and has_answer=1', (rid,)).fetchone()[0]
    print(rid, dict(r) if r else '无', '实存题 %d 答 %d' % (n, na))
print()
print('同名"两条直线"卷全部:')
for r in c.execute("select id,path,question_count,answer_count,parse_status from resources where name like '%两条直线的位置关系%'"):
    print(' ', r['id'], r['question_count'], r['answer_count'], r['parse_status'], r['path'][-52:])
