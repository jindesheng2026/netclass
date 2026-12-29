# -*- coding: utf-8 -*-
import json, sys
d = json.load(open(r'data\export\replay_初中数学_20261215.json', encoding='utf-8'))
want = sys.argv[1:] or ['740660', '742951']
for k in want:
    v = d[k]
    print('== 卷%s  库%d 复现%d 全同%d' % (k, v['lib'], v['box'], v['same']))
    for it in v['diff'][:6]:
        print('  seq%s' % it['src_seq'])
        for f, val in it['diff'].items():
            print('    %-9s 库=%-60s 新=%s' % (f, repr(val[0])[:60], repr(val[1])[:60]))
