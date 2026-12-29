# -*- coding: utf-8 -*-
"""抽查"答案册(文末集中)"判定：打印文本尾部"""
import os, csv
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
rows = [r for r in csv.DictReader(open(os.path.join(OUT, 'D11_结构三分类_20261210.csv'), encoding='utf-8-sig'))
        if r['结构分类'] == '答案册']
print('答案册 %d 卷，抽 3 卷看尾部：' % len(rows))
for r in rows[:3]:
    ctx = '_d11_ctx2' if r['批次'] == '600训练集' else '_d11_ctx'
    t = open(os.path.join(OUT, ctx, '%s.txt' % r['rid']), encoding='utf-8').read()
    lines = [x.strip() for x in t.split('\n') if x.strip()]
    pos = float(r['答案位置'])
    print('\nrid=%s 位置%.2f 标记/题%.2f %s' % (r['rid'], pos, float(r['标记/题']), r['卷名']))
    print('   答案区起始附近：')
    cut = int(len(t) * pos)
    tail = [x for x in t[cut:].split('\n') if x.strip()][:6]
    for x in tail:
        print('     >', x[:80])
    print('   文末 4 行：')
    for x in lines[-4:]:
        print('     -', x[:80])
