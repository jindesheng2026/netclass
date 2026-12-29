# -*- coding: utf-8 -*-
"""定性 A 类受影响的 3 卷：答案区到底是真答案还是题目"""
import os, sys, re
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import parser, paper_class
OUT = os.path.join(BASE, 'data', 'export')
CTX = {'79': os.path.join(OUT, '_d11_ctx'), '600': os.path.join(OUT, '_d11_ctx2')}

for rid in ('44283', '48668', '15723'):
    p = os.path.join(CTX['600'], '%s.txt' % rid)
    if not os.path.exists(p):
        p = os.path.join(CTX['79'], '%s.txt' % rid)
    if not os.path.exists(p):
        print(rid, '无缓存')
        continue
    lines = open(p, encoding='utf-8').read().split('\n')
    a0 = parser.detect_answer_start(lines)
    cls = paper_class.classify('\n'.join(lines))
    off = parser.parse_lines(list(lines), keep_num=True)
    on = parser.parse_lines(list(lines), keep_num=True, route={'cls': '学生版'})
    print('\n===== rid=%s 分类=%s 答案区@%s/%d 题 %d→%d 答案 %d→%d'
          % (rid, cls['cls'], a0, len(lines), len(off), len(on),
             sum(1 for q in off if q.get('has_answer')), sum(1 for q in on if q.get('has_answer'))))
    if a0 is not None:
        print('  答案区起点前后 5 行：')
        for x in lines[max(0, a0 - 2):a0 + 5]:
            print('    |', x.strip()[:74])
    print('  off 有答案的题：')
    for q in off:
        if q.get('has_answer'):
            print('    题%-3s 答案: %s' % (q['seq'], re.sub(r'\s+', ' ', q.get('answer') or '')[:60]))
    print('  on 新增的题（题干）：')
    for q in on[len(off):]:
        print('    题%-3s %s' % (q['seq'], re.sub(r'\s+', ' ', q.get('stem') or '')[:64]))
