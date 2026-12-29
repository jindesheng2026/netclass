# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app, db
print(repr(app.CARET_SUP_RE.pattern))
print(app._caret_sup(u'1﹣2019×（﹣1）^(2019)＝2020'))
print(app._caret_sup(u'mx^(|5﹣n|)y+xy'))
with app.app.test_request_context('/'):
    print(app.render_q(u'mx^(|5﹣n|)y+xy', 735583, opt=False))
with db.db() as c:
    for qid in (1252404,1645628,1746925):
        r=c.execute('select stem,analysis from questions where id=?',[qid]).fetchone()
        print('==',qid); print(tuple(r)[0][:120]); print((tuple(r)[1] or '')[:120])
