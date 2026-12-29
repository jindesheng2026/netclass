# -*- coding: utf-8 -*-
"""结构规则三分类（题区/答案区形态），与库内标签交叉表
python tools/_d11_rule.py
"""
import os, csv, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')


def cls_struct(f):
    q = max(float(f['q_uniq']), 1)
    marks = float(f['ans_in']) + float(f['solve']) + 0.5 * float(f['ana_in'])
    per_q = marks / q
    pos = float(f['ans_pos'])
    if per_q >= 0.5:
        return '教师版(题后带答案/解析)'
    if pos < 0.98:
        return '答案册(文末集中)'
    return '学生版(无答案)'


for src, label in (('D11_大样本特征_20261210.csv', '600 卷训练集'), ('D11_特征_20261210.csv', '79 卷问题批次')):
    rows = list(csv.DictReader(open(os.path.join(OUT, src), encoding='utf-8-sig')))
    ct = collections.Counter()
    pairs = collections.Counter()
    for r in rows:
        c = cls_struct(r)
        ct[c] += 1
        pairs[(c, '学生版' if r['y'] == '0' else '教师版')] += 1
    print('\n== %s（%d 卷）规则分类：%s' % (label, len(rows), dict(ct)))
    for (c, lab), n in sorted(pairs.items()):
        print('   %-22s vs 库内标签%-4s %d' % (c, lab, n))
    if src.startswith('D11_特征'):
        for r in rows[:6]:
            print('   rid=%-7s %-24s 标记/题 %.2f 答案位置 %.2f %s'
                  % (r['rid'], cls_struct(r),
                     (float(r['ans_in']) + float(r['solve']) + 0.5 * float(r['ana_in'])) / max(float(r['q_uniq']), 1),
                     float(r['ans_pos']), (r['name'] or '')[:26]))
