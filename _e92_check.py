# -*- coding: utf-8 -*-
"""复核 _d438_plan2 的 sup 明细 + 试算  ）/）20xx 扩展"""
import json
import re
import collections

plan = json.load(open(r"E:\jin\netclass\data\export\_d438_plan2.json", encoding='utf-8'))
sup = [r for r in plan if r['kind'] == 'sup']
print('sup 题', len(sup), '位置', sum(r['n'] for r in sup))
for r in sup[:14]:
    print('--- #%s (%d处)' % (r['id'], r['n']))
    print(' 旧:', (r['old'] or '')[:110])
    print(' 新:', (r['new'] or '')[:110])

print('\n仍有 )/）20xx 的 sup 题：')
pat = re.compile(u'[)）](19|20)[0-9]{2}')
for r in sup:
    if pat.search(r['new'] or ''):
        print('  #%s %s' % (r['id'], (r['new'] or '')[:100]))
print('\n全库候选中带 ）20xx 的：')
print(sum(1 for r in plan if pat.search(r['old'] or '')))
