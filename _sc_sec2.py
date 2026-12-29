# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
SEC=re.compile(u'^[一二三四五六七八九十]+、.{0,18}$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    sh=[]
    for qid,st,anl,rname in c.execute("select q.id,q.stem,q.analysis,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1 limit 60").fetchall():
        pass
    rows=c.execute("select q.id,q.stem,q.analysis from questions q where q.pickable=1").fetchall()
    for qid,st,anl in rows:
        if not st: continue
        ls=[x.strip() for x in st.split('\n') if x.strip()]
        if len(ls)>=2 and SEC.match(ls[-1]) and not re.search(u'题|分|共',ls[-1]):
            sh.append((qid,ls))
    print('stem 命中',len(sh))
    for qid,ls in sh[:6]:
        print('==',qid,'| 尾:',ls[-1])
        print('   前一行:',ls[-2][:110])
