# -*- coding: utf-8 -*-
import csv, glob, os, sys, re
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
f = sorted(glob.glob(r'E:\jin\netclass\data\export\D7A_七上数学_*.csv'))[-1]
rows = [r for r in csv.DictReader(open(f, encoding='utf-8-sig')) if r['kind'] == 'paper']
c = Counter()
for r in rows:
    s = r['strict'] or ''
    if s == 'ok':
        c['ok'] += 1
    elif s.startswith('题号重复'):
        c['题号重复'] += 1
    elif s.startswith('偏移不恒定'):
        c['偏移不恒定'] += 1
    elif s.startswith('题号缺失'):
        c['题号缺失'] += 1
    else:
        c['其他/' + s[:6]] += 1
print('strict 分布：', dict(c))
print('\n题号重复的卷（前 10）：')
for r in rows:
    if (r['strict'] or '').startswith('题号重复'):
        print('  nq=%-3s cov=%-5s %s' % (r['nq'], r['cov'], r['name'][:52]))
print('\n偏移不恒定的卷（前 10）：')
for r in rows:
    if (r['strict'] or '').startswith('偏移不恒定'):
        print('  nq=%-3s cov=%-5s %-22s %s' % (r['nq'], r['cov'], r['strict'][:22], r['name'][:44]))
print('\n解析不足按目录：')
d = Counter()
for r in rows:
    if '解析不足' in (r['why'] or ''):
        p = r['path'].replace('D:\\资料库\\04 待归类\\新增初中数学试卷\\七上数学\\', '')
        d[p.split('\\')[0]] += 1
for k, v in d.most_common():
    print('  %-30s %d' % (k[:30], v))
