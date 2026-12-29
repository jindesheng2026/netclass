# -*- coding: utf-8 -*-
import os, csv, random
ROOT=r'E:\jin\netclass'
rows=list(csv.DictReader(open(os.path.join(ROOT,'scratch','D39','D39_abs_lost.csv'),encoding='utf-8-sig')))
print('候选',len(rows))
random.seed(7)
for r in random.sample(rows,15):
    print('#%s rid%s %s=%s | %s'%(r['qid'],r['rid'],r['letter'],r['val'],r['stem'][:55]))
    print('   ana:',r['ana'][:90])
