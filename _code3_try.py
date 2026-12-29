# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import app

BASE = u'如图，圆柱形容器高为 6cm，底面周长为 16cm，在杯内壁杯底的点 B 处有一滴蜂蜜，此时一只蚂蚁正好在杯子的上沿，与蜂蜜相对的点 A 处，则蚂蚁从 A 处沿内壁到达 B 处的最短距离为 ________．'
CASES = {
    'no_newline': BASE + u'【IMG:p26863_039.png】',
    'nl_before': BASE + u'\n【IMG:p26863_039.png】',
    'nl_both': BASE + u'\n\n【IMG:p26863_039.png】\n',
}
with app.app.test_request_context('/'):
    for k, t in CASES.items():
        h = app.render_q(t, 26863, opt=False)
        print('\n[%s]' % k)
        print(str(h)[-260:])
