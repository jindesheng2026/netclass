# -*- coding: utf-8 -*-
"""诊断单条 golden 失败：打印 up/down 是否含关键组合、skip 明细"""
import os, sys, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, 'tools'))
import supfix
OUT = os.path.join(BASE, 'data', 'export')
g = json.load(open(os.path.join(OUT, 'golden_supfix.json'), encoding='utf-8'))
qid = int(sys.argv[1])
x = next(i for i in g if i['qid'] == qid)
c = open(os.path.join(OUT, '_golden_ctx', '%d.txt' % x['rid']), encoding='utf-8').read()
up, _d = supfix.sup_ctx(c)
tup, tdown = supfix.sup_ctx(x['before'])
print('qid', qid, 'field', x['field'], 'rid', x['rid'])
print('卷级 up 条数', len(up), '含x2?', ('x', '\u00b2') in up, '含a2?', ('a', '\u00b2') in up)
print('题级 up', sorted(tup)[:10], ' 题级 down', sorted(tdown))
got, hit, skip = supfix.fix_text(x['before'], up, tdown)
print('hit', hit, 'skip', dict(skip))
print('before[:120]', x['before'][:120].replace('\n', ' '))
print('expect[:120]', x['expect'][:120].replace('\n', ' '))
print('got   [:120]', got[:120].replace('\n', ' '))
