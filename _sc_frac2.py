# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
CJK=re.compile(u'[\u4e00-\u9fff]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem from questions where pickable=1 and stem like '%'||char(10)||'%'").fetchall()
    hit=[]
    for qid,s in rows:
        lines=[x.strip() for x in s.split('\n')]
        ascii_short=[x for x in lines if 0<len(x)<=5 and not CJK.search(x) and re.search(r'[0-9A-Za-z]',x)]
        if len(ascii_short)>=2:
            hit.append((qid,ascii_short,s))
    print('命中',len(hit))
    for qid,sh,s in hit[:8]:
        print('==',qid,sh)
        print('  ',s[:140].replace('\n','⏎'))
