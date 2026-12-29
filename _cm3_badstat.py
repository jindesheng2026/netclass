# -*- coding: utf-8 -*-
u"""CM3 伪题并集统计 + 处置（出池，不删）"""
import sqlite3, sys, re, datetime
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
BAD = """(length(replace(replace(stem,' ',''),char(10),''))<=15
  OR stem LIKE '【解答】%' OR stem LIKE '【解析】%' OR stem LIKE '【分析】%' OR stem LIKE '【详解】%'
  OR stem LIKE '【答案】%' OR stem LIKE '【点评】%' OR stem LIKE '%故选%'
  OR stem NOT GLOB '*[一-龥]*')"""
print(u'伪题并集:', c.execute('SELECT count(*) FROM _cm3_add_bak_20261212 WHERE ' + BAD).fetchone()[0])
print(u'涉及卷:', c.execute('SELECT count(DISTINCT resource_id) FROM _cm3_add_bak_20261212 WHERE ' + BAD).fetchone()[0])
print(u'其中带答案:', c.execute('SELECT count(*) FROM _cm3_add_bak_20261212 WHERE has_answer=1 AND ' + BAD).fetchone()[0])
print(u'\n53042/53642 卷内分布:')
print(c.execute("SELECT count(*),sum(has_answer) FROM questions WHERE resource_id=53642").fetchone())
print(u'53642 伪题:', c.execute('SELECT count(*) FROM questions WHERE resource_id=53642 AND ' + BAD).fetchone()[0])
print(u'\n伪题最多的 10 卷:')
for x in c.execute('SELECT resource_id,count(*) n FROM _cm3_add_bak_20261212 WHERE ' + BAD + ' GROUP BY resource_id ORDER BY n DESC LIMIT 10'):
    print(u'  卷%s %d 条' % (x[0], x[1]))
