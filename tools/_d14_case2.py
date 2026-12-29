# -*- coding: utf-8 -*-
"""定位 50465 题数 10→2 的原因"""
import os, sys, re
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import parser, paper_class
OUT = os.path.join(BASE, 'data', 'export')
CTX = {'79': os.path.join(OUT, '_d11_ctx'), '600': os.path.join(OUT, '_d11_ctx2')}
for rid in ('50465', '48668'):
    p = os.path.join(CTX['600'], '%s.txt' % rid)
    if not os.path.exists(p):
        p = os.path.join(CTX['79'], '%s.txt' % rid)
    if not os.path.exists(p):
        print(rid, '无缓存'); continue
    lines = open(p, encoding='utf-8').read().split('\n')
    cls = paper_class.classify('\n'.join(lines))
    a0 = parser.detect_answer_start(lines)
    print('\nrid=%s cls=%s 答案区@%s/%d' % (rid, cls['cls'], a0, len(lines)))
    if a0 is not None:
        print('  起点附近:', [x.strip()[:40] for x in lines[a0:a0 + 3]])
    off = parser.parse_lines(list(lines), keep_num=True, route=None)
    on = parser.parse_lines(list(lines), keep_num=True, route={'cls': cls['cls']})
    print('  off %d 题，on %d 题' % (len(off), len(on)))
    print('  off 题号:', [q['seq'] for q in off][:12])
    print('  on  题号:', [q['seq'] for q in on][:12])
    print('  off 题干:', [re.sub(r'\s+', ' ', q['stem'])[:18] for q in off][:5])
    print('  on  题干:', [re.sub(r'\s+', ' ', q['stem'])[:18] for q in on][:5])
