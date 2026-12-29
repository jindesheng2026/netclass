# -*- coding: utf-8 -*-
import csv, os, collections
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B06全库分级_20261216.csv'),encoding='utf-8-sig')))
print('总命中',len(rows),' 在池',sum(1 for r in rows if r['在池']=='是'),' 非在池',sum(1 for r in rows if r['在池']=='否'))
# 分型：bracket / fffd / greek
def typ(r):
    t=[]
    if r['FFFD数']!='0': t.append('FFFD')
    if r['括号拼件']!='0': t.append('括号')
    if r['乱码数']!='0': t.append('符号')
    return '+'.join(t) or '?'
c=collections.Counter((r['在池'],r['分级'],typ(r)) for r in rows)
for k,n in sorted(c.items()):
    print(k,n)
# 按 rid 聚合计数（在池 B 档）
B=[r for r in rows if r['在池']=='是' and r['分级']=='B回源']
byrid=collections.Counter(r['资源id'] for r in B)
print('\n在池 B 档卷数',len(byrid),' 题数',len(B))
print('卷内题数 TOP10:',byrid.most_common(10))
