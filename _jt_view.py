# -*- coding: utf-8 -*-
import csv, collections
p=r'E:\jin\netclass\data\export\题干尾部页脚扫描_20261213.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
print('总',len(rows))
key=collections.Counter(r['命中'].split(':')[0] for r in rows)
print(key)
print('\n--- 孤立页字 抽样 14 ---')
n=0
for r in rows:
    if r['命中'].startswith('孤立页字'):
        n+=1
        if n>14: break
        print('rid=%s q=%s pk=%s | ...%s' % (r['rid'],r['qid'],r['pickable'],r['尾部原文'].replace('\n',' / ')[-100:]))
print('\n--- 专题NN 抽样 8 ---')
n=0
for r in rows:
    if r['命中'].startswith('专题NN'):
        n+=1
        if n>8: break
        print('rid=%s q=%s | %s' % (r['rid'],r['qid'],r['尾部原文'].replace('\n',' / ')[-90:]))
print('\n--- 题型N 抽样 10 ---')
n=0
for r in rows:
    if r['命中'].startswith('题型N'):
        n+=1
        if n>10: break
        print('rid=%s q=%s | %s' % (r['rid'],r['qid'],r['命中'][:50],'||',r['尾部原文'].replace('\n',' / ')[-70:]))
