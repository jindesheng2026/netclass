# -*- coding: utf-8 -*-
r"""sample_ad.py —— 按特征各抽 6 条看真假"""
import csv, collections, random
P = r'E:\jin\netclass\data\export\广告混入_20261205.csv'
rows = list(csv.DictReader(open(P, encoding='utf-8-sig')))
by = collections.defaultdict(list)
for r in rows:
    for t in r['特征'].split('|'):
        by[t].append(r)
random.seed(3)
for t in sorted(by, key=lambda x: -len(by[x])):
    print('\n=== %s（%d 题，池内 %d）===' % (t, len(by[t]), sum(1 for x in by[t] if x['pickable'] == '1')))
    for r in random.sample(by[t], min(6, len(by[t]))):
        print('  #%s pk=%s …%s' % (r['题id'], r['pickable'], r['题干片段'][:105]))
