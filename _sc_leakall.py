# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
L=re.compile(u'(故选\\s*[：:]\\s*[A-DＡ-Ｄ]|故答案为)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem,pickable from questions").fetchall()
tot=[x for x in rows if L.search(x[3] or '')]
print('全库命中',len(tot),'| 其中池内',len([x for x in tot if x[4]==1]))
print('涉及卷',len(set(x[1] for x in tot)))
# r31769 剩下的
r=c.execute("select id,seq,substr(stem,1,60) from questions where resource_id=31769 and pickable=1").fetchall()
print('r31769 池内',len(r),'题')
for x in r: print('  s%d q%d %r'%(x[1],x[0],(x[2] or '').replace('\n','|')))
