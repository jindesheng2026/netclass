# -*- coding: utf-8 -*-
import csv, os, collections
EXP=r'E:\jin\netclass\data\export'
b15=list(csv.DictReader(open(os.path.join(EXP,'_r105_B15全库分级_20261216.csv'),encoding='utf-8-sig')))
print('B15 在池子类',collections.Counter((r['子类'],r['在池']) for r in b15))
b06=list(csv.DictReader(open(os.path.join(EXP,'_r105_B06全库分级_20261216.csv'),encoding='utf-8-sig')))
print('B06 在池分级',collections.Counter((r['分级'],r['在池']) for r in b06))
print('B06列',list(b06[0].keys()))
