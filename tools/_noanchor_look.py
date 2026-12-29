# -*- coding: utf-8 -*-
"""抽样看「无锚点」卷到底是什么内容。"""
import csv
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db
import textkit

rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'export', 'failed_scan.csv'), encoding='utf-8-sig')))
pick = [x for x in rows if x['kind'] == '无锚点']
print('无锚点 %d 卷' % len(pick))
# 文本量的分布
import statistics
lens = [int(x['n_lines']) for x in pick]
print('行数：中位 %d / 最大 %d / <=5 行的 %d 卷' % (statistics.median(lens), max(lens),
                                                sum(1 for v in lens if v <= 5)))
step = max(1, len(pick) // 12)
for x in pick[::step][:12]:
    r = db.q1("SELECT path,ext,name FROM resources WHERE id=?", (int(x['rid']),))
    print('\n=== %s %s 行%d ===' % (x['rid'], (r['name'] or '')[:50], int(x['n_lines'])))
    try:
        lines = textkit.extract_text_lines(r['path'])[0]
    except Exception as e:
        print('  读不出', e)
        continue
    for l in lines[:10]:
        s = re.sub(r'【IMG:[^】]*】', '[图]', l)
        print('   |', s[:95])
