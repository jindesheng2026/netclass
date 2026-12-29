# -*- coding: utf-8 -*-
"""D14 分类路由接线后的能力评估：同一批卷 route=off vs route=on
python tools/_d14_eval.py
"""
import os, sys, csv, re, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import parser, paper_class
OUT = os.path.join(BASE, 'data', 'export')
CTX = {'79': os.path.join(OUT, '_d11_ctx'), '600': os.path.join(OUT, '_d11_ctx2')}
ANSMARK = re.compile(r'（答案）|【答案】|答案\s*[:：]|【解析】|【详解】|【分析】')


def measure(qs):
    bad = 0
    fake = 0
    for q in qs:
        if q.get('qtype') in ('choice', 'multi') and len(q.get('options') or []) < 4:
            bad += 1
        if ANSMARK.search(q.get('stem') or ''):
            fake += 1
    return {'nq': len(qs),
            'nans': sum(1 for q in qs if q.get('has_answer')),
            'badopt': bad, 'ansfake': fake}


rows = list(csv.DictReader(open(os.path.join(OUT, 'D11_结构三分类_20261210.csv'), encoding='utf-8-sig')))
agg = collections.defaultdict(lambda: {'n': 0, 'off_nq': 0, 'on_nq': 0, 'off_nans': 0, 'on_nans': 0,
                                       'off_bad': 0, 'on_bad': 0, 'off_fake': 0, 'on_fake': 0})
detail = []
for r in rows:
    p = os.path.join(CTX['600' if r['批次'] == '600训练集' else '79'], '%s.txt' % r['rid'])
    if not os.path.exists(p):
        continue
    lines = open(p, encoding='utf-8').read().split('\n')
    cls = paper_class.classify('\n'.join(lines))['cls']
    off = measure(parser.parse_lines(list(lines), keep_num=True))
    on = measure(parser.parse_lines(list(lines), keep_num=True, route={'cls': cls}))
    g = cls if cls in ('学生版', '教师版', '答案册') else '不确定'
    a = agg[g]
    a['n'] += 1
    for o, i in (('nq', 'nq'), ('nans', 'nans'), ('badopt', 'bad'), ('ansfake', 'fake')):
        a['off_' + i] += off[o]
        a['on_' + i] += on[o]
    if any(off[k] != on[k] for k in ('nq', 'nans', 'badopt', 'ansfake')):
        detail.append([r['rid'], cls, off['nq'], on['nq'], off['nans'], on['nans'],
                       off['badopt'], on['badopt'], off['ansfake'], on['ansfake'], (r['卷名'] or '')[:34]])

print('%-8s %5s %10s %10s %10s %10s %12s %12s' % ('分类', '卷数', '题数off→on', '', '答案off→on', '', '坏选项', '假答案'))
for g in ('学生版', '教师版', '答案册', '不确定'):
    a = agg[g]
    if not a['n']:
        continue
    print('%-8s %5d %6d→%-4d %10s %6d→%-4d %5d→%-4d %5d→%-4d'
          % (g, a['n'], a['off_nq'], a['on_nq'], '', a['off_nans'], a['on_nans'],
             a['off_bad'], a['on_bad'], a['off_fake'], a['on_fake']))

wp = os.path.join(OUT, 'D14_路由接线评估_20261210.csv')
with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['rid', '分类', '题数off', '题数on', '答案off', '答案on',
                '坏选项off', '坏选项on', '假答案off', '假答案on', '卷名'])
    w.writerows(detail)
print('\n有差异的卷 %d，明细 %s' % (len(detail), wp))
for d in detail[:8]:
    print('  rid=%-7s %-5s 题%d答案%d → 题%d答案%d' % (d[0], d[1], d[2], d[4], d[3], d[5]))
