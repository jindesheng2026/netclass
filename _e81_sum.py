# -*- coding: utf-8 -*-
"""D437 step12: 未生效原因归类 + 汇总数字"""
import json
import collections

rows = [json.loads(l) for l in open(r"E:\jin\netclass\data\export\_d437_apply.jsonl", encoding='utf-8')]
c = collections.Counter()
gain = collections.Counter()
for r in rows:
    if r['new_w']:
        gain['生效'] += 1
        if r['new_w'] > r['old_w']:
            gain['放大'] += 1
        gain['Δ%d-%d' % (r['w'] // 50 * 50, (r['w'] // 50 + 1) * 50)] += 1
    else:
        if r['sat'] >= 0.20:
            c['彩底徽标/站标（sat>=0.2）'] += 1
        elif r['ink'] < 0.75:
            c['墨迹不满（ink<0.75）'] += 1
        else:
            c['其它（已被前档接管）'] += 1
print('总', len(rows))
print('生效', gain['生效'], '其中放大', gain['放大'])
print('未生效：')
for k, v in c.most_common():
    print('  ', k, v)
print('\n生效题目数', len({r['id'] for r in rows if r['new_w']}))
print('未生效题目数', len({r['id'] for r in rows if not r['new_w']}))
print('原显示宽<240 的比例：',
      sum(1 for r in rows if (r['old_w'] or 0) < 240 and r['new_w']),
      '/', sum(1 for r in rows if r['new_w']))
