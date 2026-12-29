# -*- coding: utf-8 -*-
u"""抽验 R16 回补：题干 + 新答案"""
import sqlite3, random, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id,q.qtype,q.answer,q.stem FROM q_review_log l JOIN questions q ON q.id=l.qid
                    WHERE l.code='R16'""").fetchall()
print(u'R16 回补 %d 条，随机抽验 12 条：' % len(rows))
random.seed(11)
for r in random.sample(rows, 12):
    print(u'\n#%s [%s] 答案=%r' % (r['id'], r['qtype'], r['answer']))
    print(u'  ' + (r['stem'] or u'').replace(u'\n', u' ⏎ ')[:110])
