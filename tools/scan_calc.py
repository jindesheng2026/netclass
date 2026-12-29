# -*- coding: utf-8 -*-
r"""scan_calc.py v2 —— 计算题指数/根式/分式解析缺陷（收紧版，只统计）

A1 单位上标丢失：cm2/cm3/米3/厘米3（后不接字母数字，前不接数字）
A2 代数式指数丢失：小写字母后直接跟 2/3（排除含 ^ 的 LaTeX 写法、排除编号 F1/A1）
A3 幂记号被空格切开：10 3 / l 0 7
B  根式符号丢失：题干含「根号/二次根式/算术平方根」但无 √、无图（「两个平方根」这类正常表述不算）
C  分式塌陷：题干里连续出现两行以上纯数字/运算符的孤立行（分子分母被拉平）
"""
import sqlite3, re, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\算式解析缺陷_20261205.csv'

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

A1 = re.compile(r'(?<![0-9])(?:米|厘米|分米|毫米|cm|dm|mm)([23])(?![0-9A-Za-z])')
A1M = re.compile(r'(?<=[0-9])(?:m|M)([23])(?![0-9A-Za-z])')
A2 = re.compile(r'(?<![0-9A-Za-z_])[a-z]([23])(?![0-9A-Za-z_])')
A3 = re.compile(r'(?<![0-9])10\s+([2-9])(?![0-9])')
A3B = re.compile(r'(?<![0-9])l\s*0\s*([2-9])(?![0-9])')
BKW = re.compile(r'根号|二次根式|算术平方根')
CISO = re.compile(r'^[\d\s\.\-+/×÷=]+$')

rows = list(c.execute(
    "select q.id,q.resource_id,q.seq,q.qtype,r.subject,q.stem,q.has_answer "
    "from questions q join resources r on r.id=q.resource_id "
    "where q.pickable=1 and r.subject in ('数学','物理','化学') and "
    "q.qtype in ('solve','fill','choice')"))
print('数学/物理/化学 可算题 %d 道' % len(rows))

res = []
for r in rows:
    s = r['stem'] or ''
    hits = []
    if A1.search(s) or A1M.search(s):
        hits.append('A1单位上标')
    if '^' not in s and A2.search(s):
        hits.append('A2指数')
    if A3.search(s) or A3B.search(s):
        hits.append('A3幂记号')
    if (BKW.search(s) and '√' not in s and '【IMG' not in s and '【FIG' not in s
            and len(s) > 15):
        hits.append('B根号丢失')
    lines = [x.strip() for x in s.split('\n') if x.strip()]
    iso = sum(1 for x in lines if CISO.match(x))
    if iso >= 2 and len(lines) >= 3:
        hits.append('C分式塌陷')
    if hits:
        res.append((r, hits))

from collections import Counter
cnt = Counter(h for _, hs in res for h in hs)
print('命中题数 %d' % len(res))
for k, v in cnt.most_common():
    print('  %s: %d' % (k, v))

print('\n--- 每类样例 3 条 ---')
for want in ('A1单位上标', 'A2指数', 'A3幂记号', 'B根号丢失', 'C分式塌陷'):
    n = 0
    for r, hs in res:
        if want in hs:
            print('[%s] #%d 卷%d %s' % (want, r['id'], r['resource_id'], r['subject']))
            print('   %r' % (r['stem'] or '')[:180])
            n += 1
            if n >= 3:
                break
    print()

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '科目', '类型', '命中', '题干前 140 字'])
    for r, hs in res:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['subject'], r['qtype'],
                    '+'.join(hs), (r['stem'] or '')[:140]])
print('清单 ->', OUT)
c.close()
