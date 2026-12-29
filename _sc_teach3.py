# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u'的考查：|备考建议|考情分析|命题预测|考情透视|目标导航|夯实基础知识|注重动态思维')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select q.id,q.resource_id,q.seq,q.stem,q.answer,r.name from questions q
                      join resources r on r.id=q.resource_id where q.pickable=1""").fetchall()
for r in rows:
    s=r[3] or ''
    if not PAT.search(s): continue
    print('%d | rid%d seq%s | len%d' % (r[0],r[1],r[2],len(s)))
    print('   S:', s[:110].replace('\n','⏎'))
    print('   A:', (r[4] or '')[:40].replace('\n','⏎'))
