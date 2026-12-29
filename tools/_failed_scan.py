# -*- coding: utf-8 -*-
"""给 695 卷 failed 分型：例/变式锚点型、地名前缀型、空括号型、常规型、读不出。
只读。结果写 data\\export\\failed_scan.csv 并在屏幕汇总。"""
import csv
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db
import parser
import textkit

EV = re.compile(r'^\s*【\s*(例|例题|变式|真题)\s*(\d{1,3})(?:\s*[-－—]\s*(\d{1,3}))?\s*】')
GEO = re.compile(r'^[\s]*[（(][^）)]{2,20}[）)]\s*(\d{1,3})\s*[.．、]\s*')
BLANK = re.compile(r'[（(][\s　]{2,}[）)]\s*$')

rows = db.qall("SELECT id,name,path,ext,grade,subject FROM resources WHERE parse_status='failed' ORDER BY id")
out = []
for i, r in enumerate(rows, 1):
    rec = {'rid': r['id'], 'name': (r['name'] or '')[:44], 'ext': r['ext'],
           'n_ev': 0, 'n_geo': 0, 'n_blank': 0, 'n_num': 0, 'n_lines': 0, 'kind': ''}
    p = r['path']
    if not p or not os.path.exists(p):
        rec['kind'] = '文件缺失'
        out.append(rec)
        continue
    try:
        lines = textkit.extract_text_lines(p)[0]
    except Exception as e:
        rec['kind'] = '读不出:%s' % type(e).__name__
        out.append(rec)
        continue
    rec['n_lines'] = len(lines)
    rec['n_ev'] = sum(1 for l in lines if EV.match(l))
    rec['n_geo'] = sum(1 for l in lines if GEO.match(l) and not parser.NUM_LINE.match(l))
    rec['n_blank'] = sum(1 for l in lines if BLANK.search(l) and not re.match(r'^\s*[A-DＡ-Ｄ][．.、]', l))
    rec['n_num'] = sum(1 for l in lines if parser.NUM_LINE.match(l))
    if rec['n_ev'] >= 3 and rec['n_ev'] > rec['n_num']:
        rec['kind'] = '例变式锚点'
    elif rec['n_geo'] >= 4 and rec['n_geo'] > rec['n_num']:
        rec['kind'] = '地名前缀'
    elif rec['n_blank'] >= 4 and rec['n_num'] < 3:
        rec['kind'] = '空括号'
    elif rec['n_num'] >= 5:
        rec['kind'] = '有题号但少'
    else:
        rec['kind'] = '无锚点'
    out.append(rec)
    if i % 50 == 0:
        print('  ...%d' % i, flush=True)

path = os.path.join(ROOT, 'data', 'export', 'failed_scan.csv')
with open(path, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)

from collections import Counter
c = Counter((x['kind'], x['ext']) for x in out)
print('\n== 分型 × 扩展名 ==')
for (k, e), n in sorted(c.items(), key=lambda t: -t[1]):
    print('  %-12s %-6s %4d' % (k, e, n))
print('\n== 分型合计 ==')
for k, n in Counter(x['kind'] for x in out).most_common():
    print('  %-12s %4d' % (k, n))
print('\n明细 -> %s' % path)
