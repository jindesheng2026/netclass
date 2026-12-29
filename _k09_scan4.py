# -*- coding: utf-8 -*-
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

rows = cur.execute("select q.id,q.pickable,q.stem,r.path,r.name from questions q join resources r on r.id=q.resource_id "
                   "where q.stem like '%|%'").fetchall()
hit = []
for r in rows:
    s = r['stem'] or ''
    if len(re.findall(u'[|｜]', s)) < 3 or '\n' in s:
        continue
    hit.append((r['id'], r['pickable'], len(re.findall(u'[|｜]', s)), s, r['path'] or '', r['name'] or ''))
print('整表并一行（无换行 + ≥3 竖线）', len(hit), '题，在池', sum(1 for x in hit if x[1] == 1))
print('  其中 docx', sum(1 for x in hit if x[4].lower().endswith('.docx')), '· pdf', sum(1 for x in hit if x[4].lower().endswith('.pdf')))
for x in hit[:10]:
    print('  #%s pipes=%d %s\n     %r' % (x[0], x[2], (x[5] or '')[:50], x[3][:130]))
con.close()
