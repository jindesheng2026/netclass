# -*- coding: utf-8 -*-
"""三分类落定：每类题量统计 + 名称/内容矛盾清单"""
import os, re, csv, sqlite3, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
rows = list(csv.DictReader(open(os.path.join(OUT, 'D10_卷三分类_20261210.csv'), encoding='utf-8-sig')))
STU = re.compile(r'学生版|原卷版|试题卷|空白卷|无答案')
TEA = re.compile(r'解析版|教师|含答案|答案|详解|全解')

stat = collections.defaultdict(lambda: [0, 0])
conf = []
for r in rows:
    cls, n = r['分类'], int(r['实际题数'])
    stat[cls][0] += 1; stat[cls][1] += n
    rate, ar = float(r['答案率']), float(r['解析率'])
    nm = r['卷名'] or ''
    why = ''
    if STU.search(nm) and (rate >= 0.6 or ar >= 0.4):
        why = '名为学生版/原卷版，但内含答案或解析'
    elif TEA.search(nm) and rate < 0.3 and n >= 5:
        why = '名为含答案/解析版，但答案率<30%'
    if why:
        conf.append([r['rid'], nm[:60], r['学科'], n, rate, ar, cls, why])

print('%-14s %-8s %-10s' % ('分类', '卷数', '题数'))
for k, (c, q) in sorted(stat.items(), key=lambda x: -x[1][1]):
    print('%-14s %-8d %-10d' % (k, c, q))
print('合计 %d 卷 / %d 题' % (sum(v[0] for v in stat.values()), sum(v[1] for v in stat.values())))
print('\n名称/内容矛盾 %d 卷' % len(conf))
print('  按类型', dict(collections.Counter(c[7] for c in conf)))
print('  按学科', dict(collections.Counter(c[2] for c in conf).most_common(5)))
wp = os.path.join(OUT, 'D10_名称内容矛盾_20261210.csv')
with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['rid', '卷名', '学科', '题数', '答案率', '解析率', '内容分类', '矛盾类型'])
    w.writerows(conf)
print('写出', wp)
