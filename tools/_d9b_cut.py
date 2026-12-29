# -*- coding: utf-8 -*-
"""#13578 切分分析（只分析，不写库）"""
import os, sys, re, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
s = con.execute("SELECT stem FROM questions WHERE id=13578").fetchone()[0]

MARK = ['第64天', '第65天', '第66天', '易错解答之', '必刷60', '第6']
pos = []
for m in MARK:
    i = s.find(m)
    if i >= 0:
        pos.append((i, m))
pos.sort()
print('标题切点:', [(i, m) for i, m in pos])
print('总长', len(s), '图', s.count('【IMG:'))

first = pos[0][0] if pos else len(s)
head = s[:first]
tail = s[first:]
print('\n--- 前段（判为 #13577 的解答）长度', len(head), '图', head.count('【IMG:'))
print('前段开头:', re.sub(r'【IMG:[^】]+】', '〔图〕', head[:200]).replace('\n', ' '))
print('前段结尾:', re.sub(r'【IMG:[^】]+】', '〔图〕', head[-200:]).replace('\n', ' '))

# 剩余段切分
segs = []
prev = 0
for i, m in pos:
    if i > prev:
        segs.append((prev, i, m))
    prev = i
segs.append((prev, len(s), 'END'))
print('\n--- 剩余段分段 ---')
for a, b, m in segs:
    t = s[a:b]
    print('  [%s] 起于%d 长%d 图%d 开头: %s' % (m, a, len(t), t.count('【IMG:'),
          re.sub(r'【IMG:[^】]+】', '〔图〕', t[:70]).replace('\n', ' ')))
con.close()
