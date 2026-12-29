# -*- coding: utf-8 -*-
u"""回滚 FX 试点卷：从 _fx_bak_20261212 恢复原题"""
import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
RIDS = (742613, 742769, 742870, 743298)
cols = [x[1] for x in c.execute('PRAGMA table_info(questions)')]
for rid in RIDS:
    rows = c.execute('SELECT payload FROM _fx_bak_20261212 WHERE rid=?', (rid,)).fetchall()
    if not rows:
        print(u'卷%d 无备份，跳过' % rid)
        continue
    c.execute('DELETE FROM questions WHERE resource_id=?', (rid,))
    for r in rows:
        d = json.loads(r['payload'])
        keys = [k for k in cols if k in d]
        sql = 'INSERT INTO questions(%s) VALUES(%s)' % (','.join(keys), ','.join(['?'] * len(keys)))
        c.execute(sql, [d[k] for k in keys])
    c.commit()
    print(u'卷%d 恢复 %d 题' % (rid, len(rows)))
c.execute("""UPDATE resources SET question_count=(SELECT count(*) FROM questions q WHERE q.resource_id=resources.id),
    answer_count=(SELECT count(*) FROM questions q WHERE q.resource_id=resources.id AND q.has_answer=1)
    FROM (SELECT DISTINCT rid FROM _fx_bak_20261212) b WHERE b.rid=resources.id""")
c.commit()
print(u'计数已恢复')
for rid in RIDS:
    n = c.execute('SELECT count(*),sum(has_answer) FROM questions WHERE resource_id=?', (rid,)).fetchone()
    print(u'  卷%d 现有 %d 题 / %d 答' % (rid, n[0], n[1] or 0))
