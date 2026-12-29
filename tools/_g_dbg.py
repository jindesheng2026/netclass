# -*- coding: utf-8 -*-
import csv, collections, sys, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fp = sys.argv[1]
rows = list(csv.DictReader(open(fp, encoding='utf-8-sig')))
print('失败 %d 条' % len(rows))
print('按 kind', collections.Counter(r['kind'] for r in rows))
print('按 field', collections.Counter(r['field'] for r in rows))
print('按 why', collections.Counter(r['why'] for r in rows))


def diff(e, g):
    n = min(len(e), len(g))
    i = next((k for k in range(n) if e[k] != g[k]), n)
    s = max(0, i - 25)
    return e[s:i + 30].replace('\n', ' '), g[s:i + 30].replace('\n', ' ')

for r in rows[:10]:
    e, g = diff(r['expect'], r['got'])
    print('\n#%s %s %s' % (r['qid'], r['field'], r['kind']))
    print('  expect: %s' % e)
    print('  got   : %s' % g)
