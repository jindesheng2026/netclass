# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
os.environ['PARSE_ABSORB'] = '1'
import app

rid = 742057
IMG = '【IMG:p742057_x2_1_90.png】'

variants = {
 'A 现状(图在③后)': '观察图形，下列说法正确的个数是() ①过点A有且只有一条直线与直线BD平行； ②平面内，过点A有且只有一条直线AC 垂直于直线BD； ③线段AC 的长是点A到直线BD的距离； ' + IMG + '④线段AB 、AC 、AD 中，线段AC 最短，根据是两点之间，线段最短．',
 'B 图移到末尾': '观察图形，下列说法正确的个数是() ①过点A有且只有一条直线与直线BD平行； ②平面内，过点A有且只有一条直线AC 垂直于直线BD； ③线段AC 的长是点A到直线BD的距离； ④线段AB 、AC 、AD 中，线段AC 最短，根据是两点之间，线段最短． ' + IMG,
 'C 图在()后': '观察图形，下列说法正确的个数是() ' + IMG + ' ①过点A有且只有一条直线与直线BD平行； ②平面内，过点A有且只有一条直线AC 垂直于直线BD； ③线段AC 的长是点A到直线BD的距离； ④线段AB 、AC 、AD 中，线段AC 最短，根据是两点之间，线段最短．',
 'D 图独立换行': '观察图形，下列说法正确的个数是()\n' + IMG + '\n①过点A有且只有一条直线与直线BD平行； ②平面内，过点A有且只有一条直线AC 垂直于直线BD； ③线段AC 的长是点A到直线BD的距离； ④线段AB 、AC 、AD 中，线段AC 最短，根据是两点之间，线段最短．',
}
with app.app.test_request_context('/'):
    for k, v in variants.items():
        out = app.render_q(v, rid, opt=False)
        # 抽出 img 标签片段
        pos = out.find('<img')
        seg = out[pos:pos + 160] if pos >= 0 else '(无)'
        print('=' * 90)
        print(k)
        print('  ', seg)
        print('  before:', repr(out[max(0, pos - 30):pos]))
