# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
print('=== 评分标准类单独看 ===')
rows = c.execute("""SELECT r.id,r.name,r.question_count,r.answer_count,
 (SELECT COUNT(*) FROM questions q WHERE q.resource_id=r.id AND q.pickable=1) n
 FROM resources r WHERE r.is_answer_key=0 AND r.name LIKE '%评分标准%' AND r.name NOT LIKE '%答案%'
 ORDER BY n DESC""").fetchall()
print('卷数', len(rows), ' 有在池题', sum(1 for r in rows if r['n']))
for r in rows[:15]:
    print(' ', r['id'], r['n'], (r['name'] or '')[:56])
print('=== CSV 里判答案卷/混合卷的 ===')
import csv
p = r'data\export\答案卷补漏_评分标准解析_20261212.csv'
with open(p, encoding='utf-8-sig') as f:
    for x in csv.reader(f):
        if x[4] in ('答案卷', '混合卷'):
            print(' ', x[0], x[2], x[3], x[4], x[1][:60])
