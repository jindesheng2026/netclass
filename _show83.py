# -*- coding: utf-8 -*-
import csv
p=r'E:\jin\netclass\data\export\行切块吸附_更新明细_dry_20261213.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
print('总数', len(rows), '题干变', sum(1 for r in rows if r['题干变']=='Y'))
t=list(csv.DictReader(open(r'E:\jin\netclass\data\export\行切块吸附_重解台账_20261213.csv',encoding='utf-8-sig')))
print('台账更新合计', sum(int(r['更新题数']) for r in t), '跳过合计', sum(int(r['跳过题数(IMG变)']) for r in t))
print('配对合计', sum(int(r['配对题数']) for r in t))
print('\n--- 题干变 全部（最多25条）---')
n=0
for r in rows:
    if r['题干变']!='Y': continue
    n+=1
    if n>25: break
    print('\n[%d] rid=%s qid=%s seq=%s sim=%s' % (n,r['rid'],r['qid'],r['seq'],r['相似度']))
    print('  旧:', r['旧题干'][:110].replace('\n',' / '))
    print('  新:', r['新题干'][:110].replace('\n',' / '))
