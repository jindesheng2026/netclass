# -*- coding: utf-8 -*-
import csv, os, collections
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B06分级_20261216.csv'),encoding='utf-8-sig')))
for g in ['A可留池','B回源','C出池候选']:
    sub=[r for r in rows if r['分级']==g]
    print('='*10,g,len(sub))
    for r in sub[:6]:
        print(f"  #{r['题目id']} rid{r['资源id']} seq{r['seq']} 题干{ r['题干长']} 解析{r['解析长']} 图{r['图数']} FFFD{r['FFFD数']} 乱码{r['乱码数']} ans={r['答案']}")
        print('     ',r['题干摘要'])
