# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
for qid,rid in ((1706455,733852),(1737078,735391),(1753754,735713)):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=600000')
        s=c.execute('select stem from questions where id=?',[qid]).fetchone()[0]
    with app.app.test_request_context('/'):
        html=app.render_q(s,str(rid))
    mh=re.findall(r'max-height:[^;"]+',html)
    print(qid,'max-height:',mh[:3],'| len',len(html))
print('058 formula=',app._wmf_is_formula('733852','p733852_058.png'))
print('035 formula=',app._wmf_is_formula('735391','p735391_035.png'))
print('033 formula=',app._wmf_is_formula('735713','p735713_033.png'))
