# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    hits=[]
    for qid,st in c.execute("select id,stem from questions where pickable=1 and stem like '%分式%'").fetchall():
        if not st: continue
        s=st.replace('\n',' ').strip()
        if re.search(u'分式[\\s\\u3000]*的', s) and u'IMG' not in s:
            hits.append((qid,s))
    print('窄口径',len(hits))
    for qid,s in hits[:15]: print(qid,'|',s[:110])
