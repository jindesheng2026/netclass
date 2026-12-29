# -*- coding: utf-8 -*-
import csv, re
SUB=re.compile(u'[\u2080-\u2089]')
SUP=re.compile(u'[\u00b2\u00b3\u00b9\u2070\u2074-\u2079\u207a-\u207f]')
p=r'E:\jin\netclass\data\export\行切块吸附_更新明细_dry_20261213.csv'
rows=[r for r in csv.DictReader(open(p,encoding='utf-8-sig')) if r['题干变']=='Y']
sus=[]; ok=[]
for r in rows:
    o,n=r['旧题干'],r['新题干']
    ds=len(SUB.findall(n))-len(SUB.findall(o))
    dp=len(SUP.findall(n))-len(SUP.findall(o))
    if ds>0 and dp<=0: sus.append((r,ds,dp))
    else: ok.append((r,ds,dp))
print('题干变',len(rows),'可疑(新增下标、未新增上标)',len(sus),'保留',len(ok))
print('\n--- 可疑样例 ---')
for r,ds,dp in sus[:12]:
    print('rid=%s qid=%s ds=%d dp=%d' % (r['rid'],r['qid'],ds,dp))
    print('  旧:', r['旧题干'][:80].replace('\n',' / '))
    print('  新:', r['新题干'][:80].replace('\n',' / '))
