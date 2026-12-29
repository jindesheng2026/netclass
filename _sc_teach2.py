# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u'的考查：|备考建议|考情分析|命题预测|考情透视|目标导航|夯实基础知识|注重动态思维')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select q.id,q.resource_id,q.seq,q.stem,r.name,r.category from questions q
                      join resources r on r.id=q.resource_id where q.pickable=1""").fetchall()
hits=[r for r in rows if PAT.search(r[3] or '')]
print('命中',len(hits))
cnt={}
for r in hits: cnt[r[1]]=cnt.get(r[1],0)+1
print('涉及卷',len(cnt))
for rid,n in sorted(cnt.items(), key=lambda x:-x[1])[:16]:
    print('  rid',rid,'n',n)
print()
for r in hits[:10]:
    print(r[0],'|',r[1],'|',r[4],'|',(r[3] or '')[:50].replace('\n','⏎'))
