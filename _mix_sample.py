# -*- coding: utf-8 -*-
u"""抽样看题干混答案的具体形态"""
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)
MARKS = [u'答：', u'分析：', u'解答：']
for m in MARKS:
    print(u'\n===== 标记「%s」抽样 =====' % m)
    rows = c.execute("""SELECT q.id,q.resource_id,q.stem,q.answer,q.has_answer,r.subject
        FROM questions q JOIN resources r ON r.id=q.resource_id
        WHERE q.pickable=1 AND q.stem LIKE ? GROUP BY q.resource_id LIMIT 1 OFFSET 0
        """, ('%%%s%%' % m,)).fetchall()
    rows = c.execute("""SELECT q.id,q.resource_id,q.stem,q.answer,q.has_answer,r.subject
        FROM questions q JOIN resources r ON r.id=q.resource_id
        WHERE q.pickable=1 AND q.stem LIKE ? LIMIT 5""", ('%%%s%%' % m,)).fetchall()
    for i, rid, stem, ans, ha, subj in rows:
        print(u'\n#%d 卷%d %s 答=%d 现有答案=%r' % (i, rid, subj or u'—', ha, (ans or u'')[:30]))
        print(u'  stem=%r' % ((stem or '')[:220]))
