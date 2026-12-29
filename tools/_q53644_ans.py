# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
print('答案样例:')
for r in c.execute("SELECT seq,answer,analysis FROM questions WHERE resource_id=53644 AND answer<>'' ORDER BY seq LIMIT 10"):
    print(' ', r['seq'], repr((r['answer'] or '')[:50]))
print('\n613-640:')
for r in c.execute('SELECT seq,stem,answer FROM questions WHERE resource_id=53644 AND seq BETWEEN 613 AND 640'):
    print(' ', r['seq'], repr((r['stem'] or '')[:45]), '|', repr((r['answer'] or '')[:35]))
