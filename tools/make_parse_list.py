# -*- coding: utf-8 -*-
"""从 resources 生成待解析清单 CSV（只取 doc/docx/pdf 的 pending）

  python tools/make_parse_list.py 物理 数学
"""
import csv, os, sqlite3, sys

ROOT = r'E:\jin\netclass'
db = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
db.row_factory = sqlite3.Row

for subject in sys.argv[1:]:
    rows = db.execute("""select id,name,path,ext,size from resources
        where subject=? and parse_status='pending' and ext in ('.doc','.docx','.pdf')
        order by ext, id""", (subject,)).fetchall()
    out = os.path.join(ROOT, 'data', '待解析_%s.csv' % subject)
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['id', 'name', 'path', 'ext', 'size'])
        for r in rows:
            w.writerow([r['id'], r['name'], r['path'], r['ext'], r['size'] or 0])
    from collections import Counter
    print('%s: %d 卷 -> %s  %s' % (subject, len(rows), out, dict(Counter(r['ext'] for r in rows))))
