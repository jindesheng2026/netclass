# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import app, mathfmt
tests=[
 u'2x² - [-3(-(1/3)x² - (2/3)xy) - 2y²] + 2xy',
 u'2x² - [-3(-⅓x² - ⅔xy) - 2y²] + 2xy',
 u'2x² - [-3(-\\frac{1}{3}x² - \\frac{2}{3}xy) - 2y²] + 2xy',
 u'(x - 1/2)² + |y+1| = 0',
 u'x² + 2y²，2¼',
]
with app.app.test_request_context('/'):
    for t in tests:
        print('IN :',t)
        print('OUT:', str(app.render_q(t, 740103, opt=False))[:400])
        print()
print('mathify 直接:', mathfmt.mathify(u'2x² - [-3(-(1/3)x² - (2/3)xy)]') )
