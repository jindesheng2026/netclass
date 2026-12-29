# -*- coding: utf-8 -*-
import json
bak = json.load(open(r'E:\jin\netclass\data\backup\题干水印扩面_20261208_164737.json', encoding='utf-8'))
for x in bak:
    if len(x['new']) < 14:
        print('#%s' % x['qid'])
        print('  旧: %r' % x['old'][:160])
        print('  新: %r' % x['new'][:80])
