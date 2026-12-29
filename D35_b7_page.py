# -*- coding: utf-8 -*-
import csv,re
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D35\banner_strip_keep.csv',encoding='utf-8-sig')))
print('总',len(rows))
for r in rows:
    nt=r['new_tail']
    if re.search(r'页',nt):
        print('#%s 尾:%s'%(r['qid'],repr(nt)))
