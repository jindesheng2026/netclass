import sqlite3, sys, time
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
t = time.time()
c.execute('DROP TABLE IF EXISTS temp.qa')
c.execute('CREATE TEMP TABLE qa AS SELECT resource_id AS rid, COUNT(*) AS c FROM questions '
          'WHERE has_answer=1 AND COALESCE(opts_bad,0)=0 GROUP BY resource_id')
c.execute('CREATE INDEX temp.ix_qa ON qa(rid)')
n = c.execute('SELECT COUNT(*) FROM qa').fetchone()[0]
print('聚合卷数', n, '%.1fs' % (time.time() - t))
c.execute('UPDATE resources SET answer_count=COALESCE((SELECT c FROM qa WHERE qa.rid=resources.id),0) '
          'WHERE id IN (SELECT rid FROM qa)')
c.commit()
print('更新完成 %.1fs' % (time.time() - t))
print('校验：answer_count 与实算不符的卷数 =',
      c.execute('SELECT COUNT(*) FROM resources r WHERE r.id IN (SELECT rid FROM qa) '
                'AND r.answer_count <> (SELECT c FROM qa WHERE qa.rid=r.id)').fetchone()[0])
print('answer_count=0 且 question_count>0 的卷 =',
      c.execute('SELECT COUNT(*) FROM resources WHERE answer_count=0 AND question_count>0').fetchone()[0])
