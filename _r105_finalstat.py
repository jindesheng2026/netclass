# -*- coding: utf-8 -*-
import csv, os, collections
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
b06=list(csv.DictReader(open(os.path.join(EXP,'_r105_B06全库分级_20261216.csv'),encoding='utf-8-sig')))
b15=list(csv.DictReader(open(os.path.join(EXP,'_r105_B15全库分级_20261216.csv'),encoding='utf-8-sig')))
print('== B06 在池 ==')
c=collections.Counter((r['年级'],r['学科'],r['分级']) for r in b06 if r['在池']=='是')
for k,n in sorted(c.items()): print(' ',k,n)
print('B06 在池合计',sum(1 for r in b06 if r['在池']=='是'),' 总命中',len(b06))
print('\n== B15 在池 ==')
c2=collections.Counter((r['年级'],r['学科'],r['子类']) for r in b15 if r['在池']=='是')
for k,n in sorted(c2.items()): print(' ',k,n)
print('B15 在池合计',sum(1 for r in b15 if r['在池']=='是'),' 总命中',len(b15))
