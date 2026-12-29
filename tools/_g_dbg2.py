# -*- coding: utf-8 -*-
import os, json, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
g = json.load(open(os.path.join(OUT, 'golden_supfix.json'), encoding='utf-8'))
tgt = [x for x in g if x['qid'] in (1719126, 1772517, 1766989)]
for x in tgt:
    f = os.path.join(OUT, '_golden_ctx', '%d.txt' % x['rid'])
    txt = open(f, encoding='utf-8').read() if os.path.exists(f) else ''
    print('#%d rid=%d 缓存=%d 字  path=%s' % (x['qid'], x['rid'], len(txt), x['path']))
    for probe in ('t²', 'x²', 'ax²', 't2', 'x2'):
        print('    %s -> %s' % (probe, txt.count(probe)))
