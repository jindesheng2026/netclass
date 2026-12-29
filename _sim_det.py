# -*- coding: utf-8 -*-
import csv, re, difflib
p=r'E:\jin\netclass\data\export\行切块吸附_更新明细_dry_20261213.csv'
rows=[r for r in csv.DictReader(open(p,encoding='utf-8-sig')) if r['题干变']=='Y']
def sim(a,b):
    a=re.sub(r'\s+','',a or ''); b=re.sub(r'\s+','',b or '')
    if not a or not b: return 0.0
    return difflib.SequenceMatcher(None,a,b).ratio()
buckets=[(0,.3),(.3,.5),(.5,.7),(.7,.85),(.85,1.01)]
res=[]
for r in rows:
    res.append((sim(r['旧题干'],r['新题干']), r))
for lo,hi in buckets:
    c=[x for x in res if lo<=x[0]<hi]
    print('%.2f~%.2f : %d' % (lo,hi,len(c)))
print('\n--- 相似度<0.5 样例（疑似串位）---')
low=[x for x in res if x[0]<0.5]
for s,r in low[:8]:
    print('%.2f rid=%s seq=%s' % (s,r['rid'],r['seq']))
    print('  旧:', r['旧题干'][:70])
    print('  新:', r['新题干'][:70])
print('\n--- 相似度>=0.85 样例（格式归一）---')
