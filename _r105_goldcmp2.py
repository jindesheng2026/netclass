# -*- coding: utf-8 -*-
import csv, os
EXP=r'E:\jin\netclass\data\export'
def load(fn):
    p=os.path.join(EXP,fn)
    if not os.path.exists(p): return set()
    return set(r.get('题目id') or r.get('qid') or str(r) for r in csv.DictReader(open(p,encoding='utf-8-sig')))
new=load('golden_fail_20261217_080554.csv')
base=load('golden_fail_20261216_222623.csv')
print('新失败',len(new),'基线失败',len(base))
print('新增',new-base)
print('消失',base-new)
