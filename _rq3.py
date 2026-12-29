# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app
for qid,rid in ((1706455,733852),(1737078,735391),(1753754,735713)):
    import db
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=600000')
        r=c.execute('select stem from questions where id=?',[qid]).fetchone()
    s=r[0]
    html=app.render_q(s,str(rid))
    mh=re.findall(r'max-height:[^;"]+',html)
    wd=re.findall(r'width:[^;"]+px',html)
    print(qid,'max-height:',mh[:4],'| width:',wd[:2])
    print('   formula=',app._wmf_is_formula(str(rid),'p733852_058.png') if rid==733852 else '-')
