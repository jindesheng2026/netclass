# -*- coding: utf-8 -*-
import csv
rows=list(csv.DictReader(open(r'E:\jin\netclass\data\export\行切块吸附_入库抽样_20261213.csv',encoding='utf-8-sig')))
st=[r for r in rows if r['题干变']=='Y']
print('样本',len(rows),'题干变',len(st))
for r in st:
    print('\nrid=%s seq=%s sim=%s' % (r['rid'],r['seq'],r['相似度']))
    print('  旧:', r['旧题干'][:95].replace('\n',' / '))
    print('  新:', r['新题干'][:95].replace('\n',' / '))
