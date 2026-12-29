# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
L=re.compile(u'(故选\\s*[：:]\\s*[A-DＡ-Ｄ]|故答案为)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem from questions where pickable=1").fetchall()
ids=[x for x in rows if L.search(x[3] or '')]
print('池内命中',len(ids))
with db.db() as c2:
    c2.execute('PRAGMA busy_timeout=900000')
    for qid,rid,seq,st in ids[:6]:
        fl=c2.execute("select flag,sev,active from quality_flags where qid=?",[qid]).fetchall()
        print('  q%d r%d s%d flags=%s'%(qid,rid,seq,[tuple(x) for x in fl]))
