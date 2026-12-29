# -*- coding: utf-8 -*-
import csv, os, collections
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B06全库分级_20261216.csv'),encoding='utf-8-sig')))
def show(gbl,sub):
    R=[r for r in rows if r['年级']==gbl and r['学科']==sub and r['在池']=='是']
    B=[r for r in R if r['分级']=='B回源']; A=[r for r in R if r['分级']=='A可留池']
    print(f'\n=== {gbl}{sub} 在池 A{len(A)} B{len(B)} ===')
    # B 细分
    noimg=[r for r in B if r['图数']=='0']
    img=[r for r in B if r['图数']!='0']
    short=[r for r in B if int(r['题干长'])<15]
    print(f'  B 有图 {len(img)} / 无图 {len(noimg)}；题干<15字 {len(short)}')
    print('  无图样例:')
    for r in noimg[:6]:
        print(f"    #{r['题目id']} 题干{r['题干长']} 乱码{r['乱码数']} bracket{r['括号拼件']} | {r['题干摘要'][:42]}")
    print('  有图样例:')
    for r in img[:6]:
        print(f"    #{r['题目id']} 图{r['图数']} 题干{r['题干长']} bracket{r['括号拼件']} | {r['题干摘要'][:42]}")
for g,s in [('七年级','数学'),('九年级','数学'),('八年级','数学'),('九年级','物理')]:
    show(g,s)
