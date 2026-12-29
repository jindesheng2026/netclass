# -*- coding: utf-8 -*-
import csv, os
EXP=r'E:\jin\netclass\data\export'
def ids(fp):
    p=os.path.join(EXP,fp)
    if not os.path.exists(p): return set()
    return {r.get('题目id') or r.get('id') or list(r.values())[0] for r in csv.DictReader(open(p,encoding='utf-8-sig'))}
base=ids('golden_fail_20261216_215538.csv')
now=ids('golden_fail_20261216_222623.csv')
print('基线',len(base),'新集',len(now))
print('新增',now-base)
print('消失',base-now)
