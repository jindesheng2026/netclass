# -*- coding: utf-8 -*-
"""看 golden 卷的题数对齐差额分布，抽极端卷看题号序列"""
import csv, os, re, sys, collections, json
BASE = r'E:\jin\netclass'
OUT = os.path.join(BASE, 'data', 'export')
rows = list(csv.DictReader(open(os.path.join(OUT, 'D13_golden卷清单_20261210.csv'), encoding='utf-8-sig')))
d = collections.Counter(int(r['差额']) for r in rows)
print('差额分布（解析题数 - 题区题号数）:', dict(sorted(d.items())))
rows.sort(key=lambda r: -abs(int(r['差额'])))
print('\n极端 8 卷：')
for r in rows[:8]:
    print('  rid=%-7s %-5s %-6s 解析%2s 卷面%2s 差%+d 图片%2s 答案%s %s'
          % (r['rid'], r['ext'], r['结构分类'], r['解析题数'], r['卷面题号数'],
             int(r['差额']), r['图片数'], r['有答案'], r['卷名'][:30]))

sys.path.insert(0, BASE)
import parser
g = json.load(open(os.path.join(OUT, 'golden_paper.json'), encoding='utf-8'))
sel = [x for x in g if str(x['rid']) == rows[0]['rid']][0]
lines = open(sel['txt'], encoding='utf-8').read().split('\n')
ans_start = parser.detect_answer_start(lines)
body = lines if ans_start is None else lines[:ans_start]
nums = [(i, int(parser.NUM_LINE.match(x).group(1))) for i, x in enumerate(body) if parser.NUM_LINE.match(x)]
print('\nrid=%s 答案区起 %s / 共 %d 行；题区题号 %d 个' % (sel['rid'], ans_start, len(lines), len(nums)))
print('  题号序列:', [n for _, n in nums][:40])
print('  解析题:', [(it['seq'], it['head'][:14]) for it in sel['items'][:8]])
if ans_start:
    print('  答案区前 4 行:', [x.strip()[:40] for x in lines[ans_start:ans_start + 4]])
