# -*- coding: utf-8 -*-
"""从库生成 parse_batch 清单"""
import sqlite3, csv, os
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
SRC = r'D:\资料库\01 教学资源\初中\七年级\数学'
out = os.path.join(ROOT, 'data', 'Q7清单_20261210.csv')
rows = c.execute("select id,name,path,ext,size from resources where path like ? and parse_status='pending'",
                 (SRC + '%',)).fetchall()
with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh); w.writerow(['id', 'name', 'path', 'ext', 'size'])
    for r in rows:
        w.writerow([r[0], r[1], r[2], r[3], r[4] or 0])
print('清单 %d 卷 -> %s' % (len(rows), out))
import collections
print(dict(collections.Counter(r[3] for r in rows)))
