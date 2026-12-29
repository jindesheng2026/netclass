# -*- coding: utf-8 -*-
import sqlite3, os, json
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
print('ingest_pending 列:', [r[1] for r in c.execute('pragma table_info("ingest_pending")')])
print('总数:', c.execute('select count(*) from ingest_pending').fetchone()[0])
PAT = r'D:\资料库\01 教学资源\初中\七年级\数学%'
rows = c.execute("""select p.* from ingest_pending p where p.rid in
                    (select id from resources where path like ?) limit 3""", (PAT,)).fetchall()
for r in rows:
    d = dict(r)
    for k, v in d.items():
        print('  %s = %s' % (k, str(v)[:200]))
    print('  ---')
