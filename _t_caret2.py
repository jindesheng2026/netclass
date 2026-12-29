# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app
print(repr(app.CARET_SUP_RE.pattern))
print(app._caret_sup(u'1﹣2019×（﹣1）^(2019)＝2020'))
print(app._caret_sup(u'mx^(|5﹣n|)y+xy'))
with app.app.test_request_context('/'):
    print(app.render_q(u'mx^(|5﹣n|)y+xy，则mⁿ＝（﹣1）⁴', 735583, opt=False))
