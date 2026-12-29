# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # q1241647
    st,op,al=c.execute("select stem,options,analysis from questions where id=1241647").fetchone()
    print('=== q1241647 现状 ===')
    print('OPT:',op)
    print('ANL:',al.replace('\n','|'))
    # q1241652 / q1241663 关键片段
    for qid in (1241652,1241663):
        s=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        m=re.search(r'[a-z]\d(?=[+\-=⋅÷)])',s)
        print('=== q%d 片段 …%s…'%(qid, s[max(0,m.start()-30):m.start()+30].replace('\n','|')))
