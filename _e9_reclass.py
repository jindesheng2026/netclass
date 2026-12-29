# -*- coding: utf-8 -*-
"""不重跑预演，直接按新判定重算 30 卷结论（数据已在 json 里）"""
import json
import sys

sys.path.insert(0, r'.')
import replay as R

d = json.load(open(r'data\export\replay_30_20261215.json', encoding='utf-8'))
tally = {}
for k, v in d.items():
    m = {'lib': v['lib'], 'box': v['box'], 'only_lib': v['only_lib'],
         'ans_lost': v['ans_lost'], 'ans_gain': v['ans_gain'],
         'stem_shrink': v['stem_shrink'], 'stem_grow': v['stem_grow'], 'type': 0,
         'opt_lost': 0}
    # 原 dump 没单独存 type 差值，用 diff 明细里带 qtype 的条数补
    m['type'] = sum(1 for it in v['diff'] if 'qtype' in it['diff'])
    nv = R.verdict(m)
    tally[nv] = tally.get(nv, 0) + 1
    if nv != v['verdict']:
        print('卷%-8s %-4s → %-4s  (库%d 复现%d 仅库%d)' % (k, v['verdict'], nv, v['lib'], v['box'], v['only_lib']))
    v['verdict2'] = nv
json.dump(d, open(r'data\export\replay_30_20261215.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n新分布：' + ' / '.join('%s %d 卷' % (k, v) for k, v in tally.items()))
print('可换清单：' + ', '.join(k for k, v in d.items() if v['verdict2'] == '可换'))
