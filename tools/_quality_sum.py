# -*- coding: utf-8 -*-
u"""题库质量总账"""
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
q = lambda s: c.execute(s).fetchone()[0]
print(u'题库总数        ', q('SELECT count(*) FROM questions'))
print(u'在池(pickable=1)', q('SELECT count(*) FROM questions WHERE pickable=1'))
print(u'可抽(有答案)     ', q('SELECT count(*) FROM questions WHERE pickable=1 AND has_answer=1'))
print(u'在池灰显(无答案) ', q('SELECT count(*) FROM questions WHERE pickable=1 AND has_answer=0'))
print(u'选项内嵌题干     ', q("SELECT count(*) FROM questions WHERE pickable=1 AND qtype IN ('fill','solve') AND stem LIKE '%A．%' AND stem LIKE '%B．%' AND stem LIKE '%C．%'"))
print(u'  其中答案A-D明确 ', q("SELECT count(*) FROM questions WHERE pickable=1 AND qtype IN ('fill','solve') AND has_answer=1 AND answer IN ('A','B','C','D') AND stem LIKE '%A．%' AND stem LIKE '%B．%' AND stem LIKE '%C．%'"))
print()
print(u'台账（在池 / 全库）：')
for r in c.execute('SELECT code,name,last_pool,last_count FROM issue_registry ORDER BY code'):
    print(u'  %-5s %-20s %6s / %6s' % (r['code'], r['name'], r['last_pool'], r['last_count']))
