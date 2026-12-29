# -*- coding: utf-8 -*-
u"""修正回滚：每个 rid 只取最近一次备份恢复"""
import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
cols = [x[1] for x in c.execute('PRAGMA table_info(questions)')]
for rid in (742769, 742870):
    at = c.execute('SELECT MAX(at) FROM _fx_bak_20261212 WHERE rid=?', (rid,)).fetchone()[0]
    rows = c.execute('SELECT payload FROM _fx_bak_20261212 WHERE rid=? AND at=?', (rid, at)).fetchall()
    print(u'卷%d 最近一次备份 at=%s 共 %d 题' % (rid, at, len(rows)))
    c.execute('DELETE FROM questions WHERE resource_id=?', (rid,))
    for r in rows:
        d = json.loads(r['payload'])
        keys = [k for k in cols if k in d]
        sql = 'INSERT INTO questions(%s) VALUES(%s)' % (','.join(keys), ','.join(['?'] * len(keys)))
        c.execute(sql, [d[k] for k in keys])
    c.commit()
    n = c.execute('SELECT count(*),sum(has_answer) FROM questions WHERE resource_id=?', (rid,)).fetchone()
    print(u'  恢复后 %d 题 / %d 答' % (n[0], n[1] or 0))
c.execute("""UPDATE resources SET question_count=(SELECT count(*) FROM questions q WHERE q.resource_id=resources.id),
    answer_count=(SELECT count(*) FROM questions q WHERE q.resource_id=resources.id AND q.has_answer=1)
    FROM (SELECT DISTINCT rid FROM _fx_bak_20261212) b WHERE b.rid=resources.id""")
c.commit()
