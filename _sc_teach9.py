# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
SEG=re.compile(u'【备考建议】|【考情分析】|【考情透视】|【命题预测】|知识导图|核心精讲|真题研析|►题型|方法技巧|【知识拓展】|分层提分|串知识|本节知识导图')
NUM=re.compile(u'（20\\d\\d|20\\d\\d·|20\\d\\d•|20\\d\\d年')
REAL=re.compile(u'【即学即练|【例\\d|【例题|【知识再现】|【问题情境】|【操作发现】|【直接运用】|【拓展延伸】|【探究|【变式|【模型建立】|【应用拓展】')
QK=re.compile(u'____|（\\s*）|A．|A\\.|（\\d+分）')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
sus=[]
for q,rid,seq,s,a,nm in rows:
    s=s or ''
    if not SEG.search(s): continue
    if NUM.search(s): continue
    if REAL.search(s): continue
    if QK.search(s) and re.search(u'（1）|①', s): continue
    sus.append((q,rid,seq,s,a,nm))
print('判伪:',len(sus),'卷:',len(set(x[1] for x in sus)))
for x in sus: print('  ',x[0],x[1],x[2],x[5][:24],'|',x[3][:34].replace('\n','⏎'))
