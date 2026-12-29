# -*- coding: utf-8 -*-
"""七下：26 卷与库内同名卷的关系判定（同名异卷 / 同卷差异 / 零差异）"""
import csv, glob, os, statistics, collections

f = sorted(glob.glob(r'data\export\D7B_七下数学_*.csv'))[-1]
df = f.replace('D7B_七下数学_', 'D7B_差异明细_')
rows = list(csv.DictReader(open(df, encoding='utf-8-sig')))
print('差异明细', os.path.basename(df), len(rows), '条')

by = collections.defaultdict(list)
for r in rows:
    by[(r['卷名'], r['库rid'])].append(r)

res = []
for (nm, rid), rs in by.items():
    diff_type = collections.Counter(x['差异类型'] for x in rs)
    sims = [float(x['题干相似度']) for x in rs if (x['题干相似度'] or '').strip()]
    med = statistics.median(sims) if sims else None
    samestem = sum(1 for s in sims if s >= 0.85)
    difstem = sum(1 for s in sims if s < 0.85)
    if med is None:
        kind = '仅新有/仅库有（无同号可比）'
    elif difstem > 0 and med < 0.50:
        kind = '同名异卷'
    elif difstem == 0:
        kind = '同卷零题干差异'
    else:
        kind = '同卷差异'
    res.append(dict(name=nm, rid=rid, ndiff=len(rs), kind=kind,
                    med='%.2f' % med if med is not None else '-',
                    same=samestem, dif=difstem,
                    t=dict(diff_type)))

print('\n%-30s %-7s %-6s %-6s %-5s %-5s %s' % ('卷名', '库rid', '差异', '中位', '同题', '异题', '关系'))
for r in sorted(res, key=lambda x: x['kind']):
    print('%-30s %-7s %-6d %-6s %-5d %-5d %s' % (r['name'][:28], r['rid'], r['ndiff'], r['med'], r['same'], r['dif'], r['kind']))
print('\n', collections.Counter(r['kind'] for r in res))
