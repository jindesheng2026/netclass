# -*- coding: utf-8 -*-
import csv
rows=list(csv.DictReader(open(r'E:\jin\netclass\data\export\行切块吸附_入库抽样_20261213.csv',encoding='utf-8-sig')))
for i,r in enumerate(rows,1):
    print('\n[%d] rid=%s qid=%s seq=%s sim=%s' % (i,r['rid'],r['qid'],r['seq'],r['相似度']))
    print('  旧:', r['旧题干'][:110].replace('\n',' / '))
    print('  新:', r['新题干'][:110].replace('\n',' / '))
