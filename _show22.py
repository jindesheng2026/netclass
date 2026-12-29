# -*- coding: utf-8 -*-
import csv
rows=list(csv.DictReader(open(r'E:\jin\netclass\data\export\行切块吸附_更新明细_dry_20261213.csv',encoding='utf-8-sig')))
chg=[r for r in rows if r['题干变']=='Y']
print('明细',len(rows),'题干变',len(chg))
for r in chg:
    print('\nrid=%s seq=%s sim=%s' % (r['rid'],r['seq'],r['相似度']))
    print('  旧:', r['旧题干'][:100].replace('\n',' / '))
    print('  新:', r['新题干'][:100].replace('\n',' / '))
