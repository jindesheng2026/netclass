# -*- coding: utf-8 -*-
"""汇总 200 卷对照"""
import os, glob, csv, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
for f in sorted(glob.glob(os.path.join(BASE, 'data', 'export', 'D9E_重解析对照_*.csv'))):
    rows += list(csv.DictReader(open(f, encoding='utf-8-sig')))
ok = [r for r in rows if r.get('old_n') not in (None, '')]
print('卷数', len(rows), '可比', len(ok))
print('结论', collections.Counter(r.get('verdict') for r in rows))
o_n = sum(int(r['old_n']) for r in ok); n_n = sum(int(r['new_n']) for r in ok)
o_b = sum(int(r['old_bare']) for r in ok); n_b = sum(int(r['new_bare']) for r in ok)
o_a = sum(int(r['old_ansfake']) for r in ok); n_a = sum(int(r['new_ansfake']) for r in ok)
o_l = sum(int(r['old_lt4']) for r in ok); n_l = sum(int(r['new_lt4']) for r in ok)
print('题数 旧 %d -> 新 %d (%+.0f%%)' % (o_n, n_n, (n_n - o_n) * 100.0 / o_n))
print('裸数字/百题 旧 %.1f -> 新 %.1f' % (o_b * 100.0 / o_n, n_b * 100.0 / n_n))
print('答案段假题/百题 旧 %.1f -> 新 %.1f' % (o_a * 100.0 / o_n, n_a * 100.0 / n_n))
print('选项<4/百题 旧 %.1f -> 新 %.1f' % (o_l * 100.0 / o_n, n_l * 100.0 / n_n))
print('\n上标净改善卷（new_bare < old_bare 且差>=2）：')
for r in ok:
    if int(r['old_bare']) - int(r['new_bare']) >= 2:
        print('  rid=%-7s %-34s %s -> %s' % (r['rid'], r['name'][:34], r['old_bare'], r['new_bare']))
print('\n丢题最多的 8 卷：')
for r in sorted(ok, key=lambda x: -int(x['only_old']))[:8]:
    print('  rid=%-7s 旧%3s 新%3s only_old=%-3s %s' % (r['rid'], r['old_n'], r['new_n'], r['only_old'], r['name'][:40]))
print('\n新增最多的 8 卷：')
for r in sorted(ok, key=lambda x: -int(x['only_new']))[:8]:
    print('  rid=%-7s 旧%3s 新%3s only_new=%-3s %s' % (r['rid'], r['old_n'], r['new_n'], r['only_new'], r['name'][:40]))
