# -*- coding: utf-8 -*-
u"""按全量快照恢复两卷试点数据"""
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)
c.execute("ATTACH DATABASE 'data/backup/app_20261212_0920.db' AS bk")
c.execute('DELETE FROM questions WHERE resource_id IN (742769,742870)')
c.execute('INSERT INTO questions SELECT * FROM bk.questions WHERE resource_id IN (742769,742870)')
c.commit()
for rid in (742769, 742870):
    n = c.execute('SELECT count(*),sum(has_answer) FROM questions WHERE resource_id=?', (rid,)).fetchone()
    print(u'卷%d 已按快照恢复 -> %d 题 / %s 答' % (rid, n[0], n[1]))
c.execute('''UPDATE resources SET question_count=(SELECT count(*) FROM questions q WHERE q.resource_id=resources.id),
    answer_count=(SELECT count(*) FROM questions q WHERE q.resource_id=resources.id AND q.has_answer=1)
    WHERE id IN (742769,742870)''')
c.commit()
print(u'计数同步完成')
