# -*- coding: utf-8 -*-
u"""CM3 伪题出池（pickable=0），保留数据可回滚"""
import sqlite3, sys, datetime
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
BAD = """(length(replace(replace(stem,' ',''),char(10),''))<=15
  OR stem LIKE '【解答】%' OR stem LIKE '【解析】%' OR stem LIKE '【分析】%' OR stem LIKE '【详解】%'
  OR stem LIKE '【答案】%' OR stem LIKE '【点评】%' OR stem LIKE '%故选%'
  OR stem NOT GLOB '*[一-龥]*')"""
now = datetime.datetime.now().isoformat(timespec='seconds')
c.execute('CREATE TABLE IF NOT EXISTS _cm3_bad_bak_20261212(qid INTEGER PRIMARY KEY, rid INT, at TEXT)')
c.execute("INSERT OR REPLACE INTO _cm3_bad_bak_20261212(qid,rid,at) SELECT id,resource_id,? FROM _cm3_add_bak_20261212 WHERE "
          + BAD, (now,))
c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) SELECT id,resource_id,'CM3BAD','pool_out',substr(stem,1,40),2,? FROM _cm3_add_bak_20261212 WHERE "
          + BAD + " AND pickable=1", (now,))
n = c.execute('UPDATE questions SET pickable=0 WHERE id IN (SELECT id FROM _cm3_bad_bak_20261212) AND pickable=1').rowcount
c.commit()
print(u'出池 %d 条' % n)
c.execute("CREATE TEMP TABLE _a AS SELECT resource_id rid,count(*) qc,sum(has_answer) ac FROM questions GROUP BY resource_id")
c.execute("UPDATE resources SET question_count=a.qc, answer_count=a.ac FROM _a a WHERE a.rid=resources.id")
c.commit()
print(u'卷级计数已同步')
print(u'初中数学 在池题/有答案:', c.execute("""SELECT sum(q.pickable),sum(q.pickable=1 AND q.has_answer) FROM questions q
  JOIN resources r ON r.id=q.resource_id WHERE r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')""").fetchone())
