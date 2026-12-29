# -*- coding: utf-8 -*-
"""生成「待解析清单」：parse_status='pending' 且扩展名可解析"""
import csv
import os
import sqlite3

ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT id,name,path,ext,size FROM resources
                    WHERE dup_of IS NULL AND parse_status='pending'
                      AND ext IN ('.doc','.docx','.pdf')
                    ORDER BY ext, size""").fetchall()
out = os.path.join(ROOT, 'data', 'pending_试卷_清单4.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['id', 'name', 'path', 'ext', 'size'])
    for r in rows:
        w.writerow([r['id'], r['name'], r['path'], r['ext'], r['size'] or 0])
from collections import Counter
cnt = Counter(r['ext'] for r in rows)
print('待解析 %d 张 -> %s' % (len(rows), out))
for k, v in cnt.most_common():
    print('  %-6s %d' % (k, v))
c.close()
