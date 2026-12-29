# -*- coding: utf-8 -*-
u"""1) 为 CM3 补入的题建快照 2) 用聚合一次同步卷级计数"""
import sys, sqlite3, time
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)
c.execute('PRAGMA journal_mode=WAL')
N = c.execute("SELECT seq FROM sqlite_sequence WHERE name='questions'").fetchone()[0]
lo = N - 76265
print(u'序列 %d，补题下限 %d' % (N, lo), flush=True)
t = time.time()
c.execute('DROP TABLE IF EXISTS _cm3_add_bak_20261212')
c.execute("CREATE TABLE _cm3_add_bak_20261212 AS SELECT * FROM questions WHERE id>=?", (lo,))
c.commit()
print(u'补题快照 %d 条（%.0fs）' % (c.execute('SELECT count(*) FROM _cm3_add_bak_20261212').fetchone()[0], time.time() - t), flush=True)
t = time.time()
c.execute("DROP TABLE IF EXISTS _tmp_agg")
c.execute("CREATE TEMP TABLE _tmp_agg AS SELECT resource_id rid, count(*) qc, sum(has_answer) ac, sum(pickable) pc, sum(pickable=1 AND has_answer=0) nac FROM questions GROUP BY resource_id")
c.execute("""UPDATE resources SET question_count=a.qc, answer_count=a.ac
    FROM _tmp_agg a WHERE a.rid=resources.id""")
c.commit()
print(u'卷级计数同步完成（%.0fs）' % (time.time() - t), flush=True)
print(u'初中数学卷/题/有答案:', c.execute("""SELECT count(DISTINCT q.resource_id),count(*),sum(q.has_answer) FROM questions q
    JOIN resources r ON r.id=q.resource_id WHERE r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')""").fetchone())
print(u'在池无答案:', c.execute("""SELECT count(*) FROM questions q JOIN resources r ON r.id=q.resource_id
    WHERE r.subject='数学' AND r.grade IN ('七年级','八年级','九年级') AND q.pickable=1 AND q.has_answer=0""").fetchone()[0])
