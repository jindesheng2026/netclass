# -*- coding: utf-8 -*-
"""检查特征失真原因：题号/选项正则命中情况"""
import os, re, csv
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
rows = list(csv.DictReader(open(os.path.join(OUT, 'D11_特征_20261210.csv'), encoding='utf-8-sig')))
for r in rows[:2] + [x for x in rows if x['y'] == '1'][:2]:
    rid = r['rid']
    t = open(os.path.join(OUT, '_d11_ctx', '%s.txt' % rid), encoding='utf-8').read()
    print('rid=%s qc=%s chars=%d 首行：' % (rid, r['qc'], len(t)))
    for line in [x for x in t.split('\n') if x.strip()][:12]:
        print('   |', line[:88])
    print('   题号行命中', len(re.findall(r'(?m)^\s*(\d{1,3})\s*[．.、,)）]\s', t)),
          '任意行首数字', len(re.findall(r'(?m)^\s*\d', t)),
          '选项', len(re.findall(r'[A-DＡ-Ｄ]\s*[．.、)）]', t)))
