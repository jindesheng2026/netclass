# -*- coding: utf-8 -*-
import csv, collections
p=r'E:\jin\netclass\data\export\行切块吸附_更新明细_dry_20261213.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
print('更新题', len(rows), '题干变', sum(1 for r in rows if r['题干变']=='Y'))
sc=[float(r['相似度']) for r in rows]
print('相似度 min=%.3f 中位=%.3f max=%.3f' % (min(sc), sorted(sc)[len(sc)//2], max(sc)))
b=[(0.8,.85),(.85,.9),(.9,.95),(.95,.99),(.99,1.001)]
for lo,hi in b: print('%.2f~%.2f: %d' % (lo,hi,sum(1 for x in sc if lo<=x<hi)))
t=list(csv.DictReader(open(r'E:\jin\netclass\data\export\行切块吸附_重解台账_20261213.csv',encoding='utf-8-sig')))
print('台账卷', len(t), '更新合计', sum(int(r['更新题数']) for r in t), '跳过合计', sum(int(r['跳过题数(IMG变)']) for r in t))
print('配对合计', sum(int(r['配对题数']) for r in t))
print('\n--- 相似度最低8条 ---')
for r in sorted(rows,key=lambda z: float(z['相似度']))[:8]:
    print('%.3f rid=%s qid=%s seq=%s' % (float(r['相似度']),r['rid'],r['qid'],r['seq']))
    print('  旧:', r['旧题干'][:80])
    print('  新:', r['新题干'][:80])
