# -*- coding: utf-8 -*-
import os, sys, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
rows=list(csv.reader(open(os.path.join(ROOT,'scratch','D39','D39_mismatch_strong.csv'),encoding='utf-8-sig')))[1:]
by=collections.defaultdict(list)
for r in rows: by[r[1]].append(r[0])
for rid,qs in sorted(by.items(),key=lambda x:-len(x[1])):
    print('rid%s  %d题: %s'%(rid,len(qs),','.join(qs)))
