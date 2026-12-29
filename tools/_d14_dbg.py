# -*- coding: utf-8 -*-
"""单卷 debug：route 前后 ans_start / 题数变化"""
import os, sys, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import parser, paper_class
OUT = os.path.join(BASE, 'data', 'export')
GOLD = {g['rid']: g for g in json.load(open(os.path.join(OUT, 'golden_paper.json'), encoding='utf-8'))}
for rid in (25812, 40124, 733095, 48668):
    if rid not in GOLD:
        print(rid, '不在 golden'); continue
    g = GOLD[rid]
    lines = open(g['txt'], encoding='utf-8').read().split('\n')
    r = paper_class.classify('\n'.join(lines))
    a0 = parser.detect_answer_start(lines)
    print('\nrid=%s cls=%s sub=%s 答案区=%s/%d' % (rid, r['cls'], r['sub'], a0, len(lines)))
    for tag, rt in (('off', None), ('on', r)):
        qs = parser.parse_lines(list(lines), keep_num=True, route=rt)
        na = sum(1 for q in qs if q.get('has_answer'))
        print('  %s: 题 %d 答案 %d' % (tag, len(qs), na))
        if tag == 'on':
            for q in qs[-3:]:
                print('     末题%s: %s' % (q['seq'], (q.get('stem') or '')[:54].replace('\n', ' ')))
