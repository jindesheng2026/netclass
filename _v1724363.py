# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app
tests=[('（滨海新区期中）如图，在数轴上表示互为相反数的两数的点是（） 【IMG:p735140_001.png】',735140),
       ('如图，抛物线y＝x²+2x+3与x轴交于点A、B 【IMG:p735140_002.png】',735140)]
with app.app.test_request_context('/'):
    for st,rid in tests:
        print('OUT:',app.render_q(st,rid))
        print()
