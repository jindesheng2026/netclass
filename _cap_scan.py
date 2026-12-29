# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u"\\^\u2019|\\^'|\\^\\u2018")
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,answer,analysis,pickable,resource_id from questions where pickable=1").fetchall()
hit=[r for r in rows if PAT.search((r[1] or '')+(r[2] or '')+(r[3] or ''))]
print('池内含 ^\' 残留',len(hit),'卷',len(set(r[5] for r in hit)))
for r in hit[:8]:
    s=(r[1] or '')
    i=s.find(u'^\u2019') if u'^\u2019' in s else s.find("^'")
    print('qid=%s | %s'%(r[0],repr(s[max(0,i-20):i+25] if i>=0 else (r[3] or '')[:50])))
