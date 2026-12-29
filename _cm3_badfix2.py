# -*- coding: utf-8 -*-
u"""CM3 伪题二次压回（用正确列名 qid）"""
import sqlite3, sys, datetime
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)
now = datetime.datetime.now().isoformat(timespec='seconds')
n = c.execute("""UPDATE questions SET pickable=0 WHERE id IN (SELECT qid FROM _cm3_bad_bak_20261212) AND pickable=1""").rowcount
c.commit()
print(u'压回 pickable=0：%d 条' % n)
c.execute("CREATE TEMP TABLE _a AS SELECT resource_id rid,count(*) qc,sum(has_answer) ac FROM questions GROUP BY resource_id")
c.execute("UPDATE resources SET question_count=a.qc, answer_count=a.ac FROM _a a WHERE a.rid=resources.id")
c.commit()
print(u'卷级计数同步完成')
print(u'全库在池:', c.execute('SELECT count(*) FROM questions WHERE pickable=1').fetchone()[0])
print(u'初中数学 在池/在池有答案:', c.execute("""SELECT sum(q.pickable),sum(q.pickable=1 AND q.has_answer) FROM questions q
  JOIN resources r ON r.id=q.resource_id WHERE r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')""").fetchone())
