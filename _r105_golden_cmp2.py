# -*- coding: utf-8 -*-
import csv, glob, os
EXP=r'E:\jin\netclass\data\export'
old=sorted(glob.glob(os.path.join(EXP,'golden_fail_20261216_204656.csv')))
new=os.path.join(EXP,'golden_fail_20261216_204656.csv')
def ids(p):
    s=set()
    for r in csv.DictReader(open(p,encoding='utf-8-sig')):
        s.add(r.get('id') or r.get('题目id') or list(r.values())[0])
    return s
oi=ids(old[0]) if old else set()
ni=ids(new)
print('old',len(oi),'new',len(ni))
print('新增',sorted(ni-oi))
print('消失',sorted(oi-ni))
