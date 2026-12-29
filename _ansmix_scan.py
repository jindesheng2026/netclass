# -*- coding: utf-8 -*-
"""题干混入答案段：全库分型统计 + 抽样（只统计，不改库）。"""
import sys, re, time, collections, random
sys.path.insert(0, r'E:\jin\netclass')
import db

A_MARK = re.compile(u'【(考查知识点|分析|解答|详解|点睛|点评|答案|解析|思路点拨|考点)】')
B_SEL = re.compile(u'(故选\\s*[A-DＡ-Ｄ]|故答案为|故填|答案是)')
C_STEP = re.compile(u'(去括号得|移项得|合并同类项得|系数化为\\s*1|两边同除以|两边同乘|解得\\s*x\\s*=|原式\\s*=)')
D_ANS = re.compile(u'(解：|证明：|答：)')

def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800 <= ord(ch) <= 0xDFFF))

t0 = time.time()
tot = 0
hit = collections.Counter()
rows = []
subj = collections.Counter()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    cur = c.execute('select id,resource_id,seq,sub,pickable,stem from questions')
    while True:
        b = cur.fetchmany(2000)
        if not b:
            break
        for q in b:
            tot += 1
            s = q[5] or ''
            kinds = []
            if A_MARK.search(s): kinds.append('A标记')
            if B_SEL.search(s): kinds.append('B选答')
            if C_STEP.search(s): kinds.append('C步骤')
            if D_ANS.search(s): kinds.append('D解证答')
            if not kinds:
                continue
            for k in kinds:
                hit[k] += 1
            hit['命中题'] += 0
            subj[q[3] or '?'] += 1
            if len(rows) < 999999:
                m = None
                for rx, name in ((A_MARK, 'A'), (B_SEL, 'B'), (C_STEP, 'C'), (D_ANS, 'D')):
                    mm = rx.search(s)
                    if mm and (m is None or mm.start() < m[0]):
                        m = (mm.start(), name)
                pos = m[0] / max(len(s), 1)
                rows.append((q[1], q[0], q[2], q[4], '/'.join(kinds), round(pos, 2), m[1], clean(s)))

n = len(rows)
print('总', tot, '命中', n, '约%.2f%%' % (n * 100.0 / tot), '%.0fs' % (time.time() - t0))
print('分型', hit.most_common())
print('学科', subj.most_common(6))
print('位置分布', collections.Counter('尾段>0.7' if r[5] > 0.7 else ('中段0.3-0.7' if r[5] > 0.3 else '前段<0.3') for r in rows))

random.seed(9)
print('\n=== 抽样 16 ===')
for r in random.sample(rows, 16):
    print('\nrid=%s seq=%s pk=%s %s 首命中=%s 位置=%.2f' % (r[0], r[2], r[3], r[4], r[6], r[5]))
    print('  ', r[7].replace('\n', ' / ')[:180])
