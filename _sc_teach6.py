# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
SEG=re.compile(u'【备考建议】|【考情分析】|【考情透视】|【命题预测】|知识导图|核心精讲|真题研析|►题型|考情透视·目标导航|方法技巧')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
pure=[]
for q,rid,seq,s,a,nm in rows:
    s=s or ''
    m=SEG.search(s)
    if not m: continue
    head=s[:m.start()]
    if len(head.strip())<40 or not re.search(u'（20.?\\d|如图|（1）|求|证明|计算', head):
        pure.append((q,rid,seq,s,a,nm))
print(len(pure))
for q,rid,seq,s,a,nm in pure:
    print('=== %d rid%d seq%d | %s' % (q,rid,seq,nm[:40]))
    print(s[:200].replace('\n','⏎'))
    print('  A:',(a or '')[:40].replace('\n','⏎'))
