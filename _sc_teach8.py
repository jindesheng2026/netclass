# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
SEG=re.compile(u'【备考建议】|【考情分析】|【考情透视】|【命题预测】|知识导图|核心精讲|真题研析|►题型|方法技巧|【知识拓展】|【方法技巧】|分层提分|串知识|本节知识导图')
NUM=re.compile(u'（20\\d\\d|（ 20\\d\\d|20\\d\\d·|20\\d\\d•|20\\d\\d年|20\\d\\d 年')
QK=re.compile(u'____|（\\s*）|A．|A\\.|（\\s*\\d+\\s*分）|（\\d+分）')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,r.name,r.ext,length(q.stem) from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
sus=[]
for q,rid,seq,s,a,nm,ext,ln in rows:
    s=s or ''
    if not SEG.search(s): continue
    if NUM.search(s): continue          # 有题号 → 真卷真题，跳过
    if QK.search(s) and re.search(u'（1）|1\\.|①', s): continue  # 有小问/选项，可能是真题干
    sus.append((q,rid,seq,s,a,nm))
print('无题号且含讲义骨架:',len(sus),'卷:',len(set(x[1] for x in sus)))
for x in sus[:25]:
    print('  %d rid%d seq%d | %s | len%d' % (x[0],x[1],x[2],x[5][:30],len(x[3])))
    print('     ',x[3][:80].replace('\n','⏎'),'| A:',(x[4] or '')[:20].replace('\n','⏎'))
