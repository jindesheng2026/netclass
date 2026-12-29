# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app
st='（滨海新区期中）如图，在数轴上表示互为相反数的两数的点是（） 【IMG:p735140_001.png】'
with app.app.test_request_context('/'):
    out=app.render_q(st, 735140)
print('--- 渲染输出 ---')
print(out)
print()
print('--- _img_px / _img_size ---')
try: print('px:',app._img_px(735140,'p735140_001.png'))
except Exception as e: print('px err',e)
try: print('size:',app._img_size(735140,'p735140_001.png'))
except Exception as e: print('size err',e)
try: print('kind:',app._img_kind(735140,'p735140_001.png'))
except Exception as e: print('kind err',e)
