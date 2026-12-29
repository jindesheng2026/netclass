# -*- coding: utf-8 -*-
r"""scan_pow.py v2 —— 幂次语境下的指数没上标（收紧版）

只认三种确凿形态：
P1 括号后紧跟 2/3：`(x－y)2` `(a+b)3`  —— 一定是平方/立方展开
P2 x 后紧跟 2/3，且题目含 因式分解|分解因式|多项式|整式|完全平方|平方差|一元二次|二次函数
P3 a/b/m/n 后紧跟 2/3，且同一题里同时出现 x2/x3（说明整题在讲幂，不是数列下标）
排除：数列|等差|等比|通项|前n项|二项式|展开式中第
"""
import sqlite3, re, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\指数未上标_20261205.csv'

BAD = re.compile(r'数列|等差|等比|通项|前 ?n ?项|二项式|展开式中第|项系数')
CTX = re.compile(r'因式分解|分解因式|多项式|整式|完全平方|平方差|一元二次|二次函数|单项式')
PAREN = re.compile(r'\)([23])(?![0-9])')
XPOW = re.compile(r'(?<![A-Za-z0-9])x([23])(?![0-9])', re.I)
APOW = re.compile(r'(?<![A-Za-z0-9])([abmn])([23])(?![0-9])')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis "
                 "from questions q join resources r on r.id=q.resource_id "
                 "where q.pickable=1 and r.subject='数学'").fetchall()
print('数学池内 %d' % len(rows))

hits = []
for r in rows:
    stem, opt = r['stem'] or '', r['options'] or ''
    txt = stem + ' ' + opt + ' ' + (r['answer'] or '') + ' ' + (r['analysis'] or '')
    if BAD.search(txt):
        continue
    p1 = PAREN.findall(txt)
    p2 = XPOW.findall(txt) if CTX.search(txt) else []
    p3 = APOW.findall(txt) if (CTX.search(txt) and XPOW.search(txt)) else []
    n = len(p1) + len(p2) + len(p3)
    if n:
        hits.append((r, n, p1[:3], p2[:3], len(p3)))

print('命中 %d 题 / %d 卷' % (len(hits), len(set(h[0][1] for h in hits))))
for r, n, p1, p2, p3 in hits[:10]:
    print('  #%s 卷%s n=%d 括号%s x幂%s abmn=%d' % (r['id'], r['resource_id'], n, p1, p2, p3))
    print('    opt=%r' % (opt[:90] if (opt := (r['options'] or '')) else ''))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '题型', '命中数', '题干', '选项'])
    for r, n, p1, p2, p3 in hits:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['qtype'], n,
                    (r['stem'] or '')[:180], (r['options'] or '')[:180]])
print('清单 ->', OUT)
c.close()
