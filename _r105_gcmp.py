# -*- coding: utf-8 -*-
import csv, os
E=r'E:\jin\netclass\data\export'
def ids(f):
    return set(r['qid'] for r in csv.DictReader(open(os.path.join(E,f),encoding='utf-8-sig')))
a=ids('golden_fail_20261216_204656.csv')
b=ids('golden_fail_20261216_213238.csv')
print('基线',len(a),'新',len(b),'新增',sorted(b-a),'消失',sorted(a-b))
