# -*- coding: utf-8 -*-
import os, csv, random
ROOT=r'E:\jin\netclass'
rows=list(csv.DictReader(open(os.path.join(ROOT,'scratch','D39','D39_abs_lost2.csv'),encoding='utf-8-sig')))
print('候选',len(rows))
random.seed(11)
for r in random.sample(rows,15):
    print('#%s rid%s | %s'%(r['qid'],r['rid'],r['stem'][:52]))
    print('   ana:',r['ana'][:95],'| ans:',r['answer'])
