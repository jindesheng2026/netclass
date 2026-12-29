# -*- coding: utf-8 -*-
"""看库内命中按「判据类型」分布，并抽样每类 5 条"""
import collections
import json
import sys

hit = json.load(open('data\\export\\答案错配_守卫复核_20261215.json', encoding='utf-8'))
g = collections.Counter()
for h in hit:
    w = h['why'].split('，')[0]
    g[w.split(' %')[0]] += 1
print('分类：')
for k, v in g.most_common():
    print('  %-22s %d' % (k, v))
sel = [h for h in hit if '裸数' in h['why'] or '比较' in h['why']]
print('\n非符号类 %d 条，抽样：' % len(sel))
for h in sel[:8]:
    print('  #%-8d 卷%-6d %-16s | %s' % (h['id'], h['rid'], repr(h['answer'])[:16], h['stem'][:60]))
