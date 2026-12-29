# -*- coding: utf-8 -*-
import re

a = u'°．\n【IMG:p734287_015.png】'
tests = [
    (u'^°\\s*[．.。]?$', u'°．'),
    (u'^°\\s*[．.。]?\\s*$', u'°．'),
    (u'^°．\\n【IMG:[^】]*】$', a),
    (u'^°\\s*[．.。]?\\s*(\\n\\s*【IMG:[^】]*】\\s*)*$', a),
    (u'^°\\s*[．.。]?\\s*（[^）]{0,50}）?\\s*(\\n\\s*【IMG:[^】]*】\\s*)*$', a),
]
for pat, s in tests:
    print(bool(re.match(pat, s)), pat, '|', repr(s)[:30])
