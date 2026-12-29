# -*- coding: utf-8 -*-
import csv, glob, os, sys, re
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
f = sorted(glob.glob(r'E:\jin\netclass\data\export\D7A_七上数学_*.csv'))[-1]
print(os.path.basename(f))
rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
paper = [r for r in rows if r['kind'] == 'paper']
print('总行 %d，paper %d，answer %d，nonpaper %d' % (
    len(rows), len(paper),
    sum(1 for r in rows if r['kind'] == 'answer'),
    sum(1 for r in rows if r['kind'] == 'nonpaper')))
print('判定：', Counter(r['verdict'] for r in paper))
print('\n原因归类：')
for k, v in Counter(re.sub(r'[（(].*', '', r['why'])[:22] for r in paper).most_common(14):
    print('  %-24s %3d' % (k, v))
print('\n可入库：')
for r in paper:
    if r['verdict'] == '可入库':
        print('  %-6s %-4s %s' % (r['nq'], r['cov'], r['name'][:56]))
print('\n库内同名（nbank>0）：%d 卷' % sum(1 for r in paper if int(r['nbank'] or 0) > 0))
same = [r for r in paper if int(r['nbank'] or 0) > 0]
for r in same[:20]:
    print('  nq=%-3s bank=%-3s diff=%+d %s' % (r['nq'], r['nbank'],
          int(r['nq'] or 0) - int(r['nbank']), r['name'][:46]))
print('\n按一级目录：')
d = defaultdict(lambda: Counter())
for r in paper:
    p = r['path'].replace('D:\\资料库\\04 待归类\\新增初中数学试卷\\七上数学\\', '')
    top = p.split('\\')[0]
    d[top][r['verdict']] += 1
for k, c in sorted(d.items()):
    print('  %-28s 可入库%2d 需确认%3d 不入库%3d' % (k[:28], c['可入库'], c['需确认'], c['不入库']))
print('\nstrict 通过率：%d/%d' % (sum(1 for r in paper if r['strict'] == 'ok'), len(paper)))
print('多套卷未分段：%d' % sum(1 for r in paper if '多套卷' in r['why']))
