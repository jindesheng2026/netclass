# -*- coding: utf-8 -*-
"""外部验证不一致样本的人工核对材料：打印 4 条不一致卷的文档片段"""
import os, csv, json, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, 'tools'))
import numpy as np, paper_class
OUT = os.path.join(BASE, 'data', 'export')
rows = list(csv.DictReader(open(os.path.join(OUT, 'D11_特征_20261210.csv'), encoding='utf-8-sig')))
m = json.load(open(os.path.join(OUT, 'D11_model.json'), encoding='utf-8'))
bad = []
for r in rows:
    t = open(os.path.join(OUT, '_d11_ctx', '%s.txt' % r['rid']), encoding='utf-8').read()
    res = paper_class.classify(t, m)
    yp = 1 if res['p_teacher'] >= 0.65 else 0
    if yp != int(r['y']):
        bad.append((r, res, t))
print('不一致 %d 条；样本 4 条：' % len(bad))
for r, res, t in bad[:4]:
    print('\nrid=%s 标签=%s(rate=%s) 模型=%s p=%.2f %s' % (r['rid'], '学生版' if r['y'] == '0' else '教师版',
          r['rate'], res['cls'], res['p_teacher'], (r['name'] or '')[:32]))
    lines = [x for x in t.split('\n') if x.strip()][:26]
    for ln in lines:
        print('   |', ln[:86])
