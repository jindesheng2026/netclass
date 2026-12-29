# -*- coding: utf-8 -*-
u"""体检：选项内嵌在题干里没切出来（qtype 错标 fill/solve）"""
import sqlite3, sys, re, random
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
q = lambda s, *a: c.execute(s, a).fetchone()[0]

LIKE = ("SELECT count(*) FROM questions WHERE pickable=1 AND qtype IN ('fill','solve') "
        "AND stem LIKE '%A．%' AND stem LIKE '%B．%' AND stem LIKE '%C．%'")
print(u'fill/solve 题干含 A．B．C． 三段：', q(LIKE))
print(u'  其中答案是单字母 A-D：',
      q("SELECT count(*) FROM questions WHERE pickable=1 AND qtype IN ('fill','solve') "
        "AND has_answer=1 AND answer IN ('A','B','C','D') AND stem LIKE '%A．%' AND stem LIKE '%B．%' AND stem LIKE '%C．%'"))

KEEP = """SELECT id,resource_id,qtype,answer,stem FROM questions WHERE pickable=1 AND qtype IN ('fill','solve')
          AND stem LIKE '%A．%' AND stem LIKE '%B．%' AND stem LIKE '%C．%'"""
rows = c.execute(KEEP).fetchall()
print(u'\n抽样 8：')
random.seed(5)
for r in random.sample(rows, min(8, len(rows))):
    print(u'\n#%s [%s] ans=%r' % (r['id'], r['qtype'], r['answer']))
    print(u'  ' + (r['stem'] or u'').replace(u'\n', u' ⏎ ')[:130])
