# -*- coding: utf-8 -*-
import sys, re, hashlib
sys.path.insert(0,r'E:\jin\netclass')
import db
def norm(s):
    s=re.sub(u'\\s+','',s or '')
    s=re.sub(u'【IMG:[^】]*】','',s)
    return s
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute('select id,seq,stem,answer from questions where resource_id=737041 and pickable=1 order by seq').fetchall()
    d={}
    for qid,seq,st,an in rows:
        k=hashlib.md5(norm(st).encode('utf-8')).hexdigest()
        d.setdefault(k,[]).append((qid,seq,an))
    dup=[v for v in d.values() if len(v)>1]
    print('本卷池内 %d，重复组 %d，涉及 %d 条'%(len(rows),len(dup),sum(len(v) for v in dup)))
    for v in dup:
        print('  ',[(x[0],x[1],(x[2] or '')[:20]) for x in v])
