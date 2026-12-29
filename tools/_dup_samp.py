# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=90)
c.row_factory = sqlite3.Row
for rid in (3129, 3137):
    tot = c.execute('SELECT count(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
    print(u'卷 %s 共 %d 题' % (rid, tot))
    rows = c.execute("""SELECT id,seq,substr(replace(coalesce(stem,''),' ',''),1,26) s
                        FROM questions WHERE resource_id=? ORDER BY seq,id""", (rid,)).fetchall()
    seen = {}
    for r in rows:
        seen.setdefault(r['s'], []).append((r['id'], r['seq']))
    for s, v in seen.items():
        if len(v) > 1:
            print(u'   %-28s %s' % (s, v))
