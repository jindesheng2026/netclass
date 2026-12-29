# -*- coding: utf-8 -*-
import os, csv, random
ROOT=r'E:\jin\netclass'
rows=list(csv.DictReader(open(os.path.join(ROOT,'scratch','D37','D37_near_wide_cand.csv'),encoding='utf-8-sig')))
random.seed(5)
for r in random.sample(rows,10):
    print('#%s rid%s %s %sx%s asp=%s seg=%s | %s'%(r['qid'],r['rid'],r['fn'],r['w'],r['h'],r['asp'],r['seg'],r['stem'][:46].replace('\n',' ')))
