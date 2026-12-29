# -*- coding: utf-8 -*-
import csv, os
EXP=r'E:\jin\netclass\data\export'
def ids(fn):
    p=os.path.join(EXP,fn)
    if not os.path.exists(p): return set()
    return {r['题目id'] if '题目id' in r else list(r.values())[0] for r in csv.DictReader(open(p,encoding='utf-8-sig'))}
old=ids('golden_fail_20261216_222623.csv'); new=ids('golden_fail_20261216_225201.csv')
print('旧',len(old),'新',len(new))
print('新增',new-old,'消失',old-new)
