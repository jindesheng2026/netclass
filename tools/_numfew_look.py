# -*- coding: utf-8 -*-
"""诊断「有题号但少」卷：有 5+ 行首题号却只切出 1~2 题，看被什么吃掉。"""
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

rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'export', 'failed_scan.csv'), encoding='utf-8-sig')))
pick = [x for x in rows if x['kind'] == '有题号但少']
print('有题号但少 %d 卷，抽 8 卷看结构\n' % len(pick))
step = max(1, len(pick) // 8)
for x in pick[::step][:8]:
    r = db.q1("SELECT path,ext,name,subject FROM resources WHERE id=?", (int(x['rid']),))
    print('=== %s %s 行%s 题号%s ===' % (x['rid'], (r['name'] or '')[:46], x['n_lines'], x['n_num']))
    try:
        lines = textkit.extract_text_lines(r['path'])[0]
    except Exception as e:
        print('  读不出', e)
        continue
    qs = parser.parse_lines(lines, subject=r['subject'] or '')
    print('  解析出 %d 题' % len(qs))
    for l in lines[:16]:
        s = re.sub(r'【IMG:[^】]*】', '[图]', l)
        print('   |', s[:92])
    print()
