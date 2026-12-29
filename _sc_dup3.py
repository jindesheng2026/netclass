# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,analysis from questions where pickable=1 and analysis like '%'||char(10)||'%'").fetchall()
    big=[]; anydup=[]
    for qid,anl in rows:
        ls=[x.strip() for x in (anl or '').split('\n') if x.strip()]
        rep=[x for x in ls if len(x)>=15 and ls.count(x)>1]
        if rep: big.append((qid,rep[0],len(rep)))
        if len(ls)>=2 and ls[-1]==ls[-2] and len(ls[-1])>=15: anydup.append(qid)
    print('解析内有≥15字重复行', len(big))
    for qid,t,cnt in big[:8]: print(' ',qid,cnt,t[:95])
    print('尾部≥15重复', len(anydup))
