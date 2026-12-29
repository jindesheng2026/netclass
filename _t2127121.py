# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app
ST=u'下列图形中，∠1与∠2互为对顶角的是（　）\n【IMG:q2127121_opts.png】'
with app.app.test_request_context('/'):
    print(str(app.render_q(ST, 739557, opt=False)))
    print('ink:',app._img_ink(739557,'q2127121_opts.png'))
    print('px:',app._img_px(739557,'q2127121_opts.png'))
    print('size:',app._img_size(739557,'q2127121_opts.png'))
