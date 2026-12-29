# -*- coding: utf-8 -*-
import csv, os
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B06分级_20261216.csv'),encoding='utf-8-sig')))
A=[r for r in rows if r['分级']=='A可留池']
bad=[r for r in A if r['括号拼件']!='0' or r['FFFD数']!='0']
print('A档',len(A),' 含括号/FFFD残留:',len(bad))
A.sort(key=lambda r:-int(r['乱码数']))
print('A档乱码最高 8:')
for r in A[:8]:
    print(f"  #{r['题目id']} 图{r['图数']} 乱码{r['乱码数']} bracket{r['括号拼件']} | {r['题干摘要'][:48]}")
B=[r for r in rows if r['分级']=='B回源']
print('\nB档',len(B),' 无图',sum(1 for r in B if r['图数']=='0'),' 含括号',sum(1 for r in B if r['括号拼件']!='0'))
# 括号拼件在 B 档占比
print('B档 bracket>0 占比',sum(1 for r in B if r['括号拼件']!='0'),'/',len(B))
