# -*- coding: utf-8 -*-
import csv
p=r'E:\jin\netclass\data\export\行切块吸附_更新明细_dry_20261213.csv'
rows=[r for r in csv.DictReader(open(p,encoding='utf-8-sig')) if r['题干变']=='Y']
print('题干变', len(rows))
pick=[]
seen=set()
for r in rows:
    if r['rid'] in seen and len(seen)<10: continue
    seen.add(r['rid']); pick.append(r)
    if len(pick)>=30: break
for i,r in enumerate(pick,1):
    print('\n[%d] rid=%s qid=%s seq=%s' % (i,r['rid'],r['qid'],r['seq']))
    print('  旧:', r['旧题干'][:150])
    print('  新:', r['新题干'][:150])
