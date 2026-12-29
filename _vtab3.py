# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1777822,1262099,1778954,1720068,1687057,1042560):
        r=c.execute("select resource_id,stem,options from questions where id=?",[qid]).fetchone()
        with app.app.test_request_context('/'):
            out=app.render_q(r[1],r[0])
        tabs=re.findall(r'<table[^>]*>.*?</table>', out, re.S)
        print('#%s  table=%d' % (qid, len(tabs)))
        for t in tabs:
            print('   ', re.sub(r'<img[^>]*>','[图]',re.sub(r'</?tr>',' ',t))[:260])
        if qid==1778954: print('   options:',r[2])
