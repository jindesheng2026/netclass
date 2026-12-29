# -*- coding: utf-8 -*-
u"""对比 base 与 rich 两轮回放"""
import csv, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'E:\jin\netclass\data\export\R11_解析回放_after3_20261211.csv'
RICH = r'E:\jin\netclass\data\export\R11_解析回放_richenv_20261211.csv'
b = {r['rid']: r for r in csv.DictReader(open(BASE, encoding='utf-8-sig'))}
c = {r['rid']: r for r in csv.DictReader(open(RICH, encoding='utf-8-sig'))}
print(u'%-8s %6s %6s %8s %8s' % (u'rid', u'base', u'rich', u'Δq', u'Δn'))
up = dn = 0
for rid in sorted(set(b) & set(c), key=lambda x: int(x)):
    qb = float(b[rid]['quality'] or 0); qc = float(c[rid]['quality'] or 0)
    nb = int(b[rid]['n'] or 0); nc = int(c[rid]['n'] or 0)
    dq = qc - qb
    if dq > 3: up += 1
    elif dq < -3: dn += 1
    print(u'%-8s %6s %6s %+8.1f %+8d' % (rid, b[rid]['quality'], c[rid]['quality'], dq, nc - nb))
print(u'\n提升 >3 分 %d 卷，下降 >3 分 %d 卷' % (up, dn))
