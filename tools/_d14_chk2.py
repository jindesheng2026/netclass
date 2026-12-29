# -*- coding: utf-8 -*-
"""核查：路由打开后新增的题是真题目还是答案行冒充"""
import os, sys, csv, re
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import parser, paper_class
OUT = os.path.join(BASE, 'data', 'export')
CTX = {'79': os.path.join(OUT, '_d11_ctx'), '600': os.path.join(OUT, '_d11_ctx2')}
rows = list(csv.DictReader(open(os.path.join(OUT, 'D14_路由接线评估_20261210.csv'), encoding='utf-8-sig')))
rows.sort(key=lambda r: -(int(r['题数on']) - int(r['题数off'])))
short_all = 0
n_all = 0
for r in rows[:5]:
    p = os.path.join(CTX['600'], '%s.txt' % r['rid'])
    if not os.path.exists(p):
        p = os.path.join(CTX['79'], '%s.txt' % r['rid'])
    lines = open(p, encoding='utf-8').read().split('\n')
    on = parser.parse_lines(list(lines), keep_num=True, route={'cls': '学生版'})
    print('\nrid=%s 题 %s→%s %s' % (r['rid'], r['题数off'], r['题数on'], r['卷名'][:30]))
    tails = on[int(r['题数off']):]
    for q in tails[:6]:
        st = re.sub(r'\s+', ' ', q.get('stem') or '').strip()
        junk = len(st) < 12 and not re.search(r'[，。？、；（]', st)
        print('   题%-3s %s %s' % (q['seq'], '[短/疑答案行]' if junk else '', st[:58]))
    for q in on:
        st = re.sub(r'\s+', ' ', q.get('stem') or '').strip()
        n_all += 1
        if len(st) < 8:
            short_all += 1
print('\n路由后全部短题干(<8字)占比 %d/%d = %.1f%%' % (short_all, n_all, 100.0 * short_all / max(n_all, 1)))
