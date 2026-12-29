# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, app
STEM=u'下列图形中，∠1与∠2互为对顶角的是（　）\n【IMG:q2127121_opts.png】'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('update questions set stem=?,options=?,images=? where id=2127121',
              [STEM,u'[]',u'["q2127121_opts.png"]'])
    c.commit()
    r=c.execute("select stem,options,images,qtype,answer from questions where id=2127121").fetchone()
    print('stem:',r[0].replace(chr(10),'~'))
    print('opts:',r[1],'ans:',r[4],'qtype:',r[3])
with app.app.test_request_context('/'):
    print('渲染:', str(app.render_q(r[0], 739557, opt=False)))
