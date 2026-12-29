# -*- coding: utf-8 -*-
import os, sys, csv, random
ROOT=r'E:\jin\netclass'
p=os.path.join(ROOT,'scratch','D38','D38_multibblank_cand.csv')
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
print('总数',len(rows))
random.seed(7); samp=random.sample(rows,min(20,len(rows)))
for r in samp:
    print('='*50,'#%s rid%s [%s] 空%s 答长%s'%(r['qid'],r['rid'],r['qtype'],r['stem_blanks'],r['ans_len']))
    print('  题干:',r['stem_head'])
    print('  答案:',repr(r['ans']))
    print('  析尾:',r['ana_tail'][:110])
