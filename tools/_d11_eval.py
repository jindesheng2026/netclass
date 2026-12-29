# -*- coding: utf-8 -*-
"""结构分类器在 600+79 卷上的评估：分布、与库内口径交叉表、输出 CSV"""
import os, sys, csv, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, 'tools'))
import paper_class
OUT = os.path.join(BASE, 'data', 'export')

res = []
for src, ctx, tag in (('D11_大样本特征_20261210.csv', '_d11_ctx2', '600训练集'),
                      ('D11_特征_20261210.csv', '_d11_ctx', '79问题批次')):
    rows = list(csv.DictReader(open(os.path.join(OUT, src), encoding='utf-8-sig')))
    ct = collections.Counter()
    cross = collections.Counter()
    for r in rows:
        t = open(os.path.join(OUT, ctx, '%s.txt' % r['rid']), encoding='utf-8').read()
        c = paper_class.classify(t)
        ct[c['cls']] += 1
        cross[(c['cls'], '学生版' if r['y'] == '0' else '教师版')] += 1
        res.append({'批次': tag, 'rid': r['rid'], '卷名': (r.get('name') or '')[:40],
                    '结构分类': c['cls'], '细分': c['sub'], '置信': round(c['conf'], 2),
                    '标记/题': c['feats']['marks_per_q'], '答案位置': c['feats']['ans_pos'],
                    '题号数': c['feats']['q_uniq'], '选项密度': c['feats']['opt_per1k'],
                    '库内标签': '学生版' if r['y'] == '0' else '教师版'})
    print('\n== %s：%s' % (tag, dict(ct)))
    for (c, lab), n in sorted(cross.items()):
        print('   %-6s vs 库内%-4s %d' % (c, lab, n))
    agree = sum(n for (c, lab), n in cross.items() if (c == '学生版') == (lab == '学生版'))
    print('   口径一致率 %.1f%%' % (agree / len(rows) * 100))

wp = os.path.join(OUT, 'D11_结构三分类_20261210.csv')
with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(res[0].keys()))
    w.writeheader(); w.writerows(res)
print('\n写出', wp, len(res), '行')
