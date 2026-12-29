# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
# 讲义骨架标记
SEG=re.compile(u'【备考建议】|【考情分析】|【考情透视】|【命题预测】|知识导图|核心精讲|真题研析|►题型|考情透视·目标导航|方法技巧')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,r.name from questions q
                      join resources r on r.id=q.resource_id where q.pickable=1""").fetchall()
pure=[]; mix=[]
for q,rid,seq,qt,s,nm in rows:
    s=s or ''
    m=SEG.search(s)
    if not m: continue
    head=s[:m.start()]
    if len(head.strip())<40 or not re.search(u'（20\d\d|如图|（1）|求|证明|计算', head):
        pure.append((q,rid,seq,qt,s,nm))
    else:
        mix.append((q,rid,seq,qt,s,nm))
print('纯讲义段（开头即骨架）:',len(pure),' 卷:',len(set(x[1] for x in pure)))
for x in pure[:14]: print('  ',x[0],'rid',x[1],'seq',x[2],'len',len(x[4]),'|',x[4][:44].replace('\n','⏎'))
print()
print('真题+尾部讲义段:',len(mix))
for x in mix[:14]: print('  ',x[0],'rid',x[1],'seq',x[2],'|',x[4][:40].replace('\n','⏎'),'||SEG@',x[4][:120].replace('\n','⏎'))
