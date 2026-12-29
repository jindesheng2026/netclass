# -*- coding: utf-8 -*-
"""汇总边界日志：每题切分依据、丢弃原因、答案区起点分布"""
import os, json, glob
from collections import Counter
D = r'E:\jin\netclass\data\export\_trace_q7'
by_c = Counter(); drop_c = Counter(); kind_c = Counter()
nq_ok = nq0 = 0; ans0 = 0; tot = 0
recs = []
for fp in glob.glob(os.path.join(D, '*.json')):
    if os.path.basename(fp).startswith('_'):
        continue
    try:
        r = json.load(open(fp, encoding='utf-8'))
    except Exception:
        continue
    tot += 1
    recs.append((r['rid'], r.get('nq', 0), r.get('nans', 0), (r.get('ans') or {}).get('start_line')))
    for it in r.get('items') or []:
        by_c[it.get('by', '?')] += 1
    for d in r.get('drops') or []:
        drop_c[d.get('why', '?')] += 1
    kind_c[(r.get('ans') or {}).get('kind') or '-'] += 1
    if r.get('nq'):
        nq_ok += 1
    if not r.get('nq'):
        nq0 += 1
    if not r.get('nans'):
        ans0 += 1
print('日志卷 %d | 切出题 %d | 0题 %d | 0答案 %d' % (tot, nq_ok, nq0, ans0))
print('\n== 每题切分依据 top12 ==')
for k, v in by_c.most_common(12):
    print('  %-28s %6d' % (k, v))
print('\n== 丢弃原因 top10 ==')
for k, v in drop_c.most_common(10):
    print('  %-24s %6d' % (k, v))
print('\n== 答案区类型 ==')
for k, v in kind_c.most_common(8):
    print('  %-34s %5d' % (k, v))
noans = [x for x in recs if x[1] and not x[2]]
noans.sort(key=lambda x: -x[1])
print('\n== 有题无答案 top10（可救量） ==')
for x in noans[:10]:
    print('  rid=%-7s 卷面%3d题 答案区@%s' % (x[0], x[1], x[3]))
print('  合计 %d 卷 / %d 题' % (len(noans), sum(x[1] for x in noans)))
