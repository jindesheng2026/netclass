# -*- coding: utf-8 -*-
"""幂等性检查：同一输入多次 parse_lines 结果应完全一致"""
import os, sys, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import parser, paper_class
OUT = os.path.join(BASE, 'data', 'export')
GOLD = {g['rid']: g for g in json.load(open(os.path.join(OUT, 'golden_paper.json'), encoding='utf-8'))}
for rid in (25812, 40124, 733095):
    g = GOLD[rid]
    lines = open(g['txt'], encoding='utf-8').read().split('\n')
    for tag, rt in (('off', None), ('on', paper_class.classify('\n'.join(lines)))):
        ns = [len(parser.parse_lines(list(lines), keep_num=True, route=rt)) for _ in range(3)]
        print('rid=%s %s 三次: %s  幂等=%s' % (rid, tag, ns, len(set(ns)) == 1))
    a0 = parser.detect_answer_start(lines)
    print('   答案区=%s' % a0)
