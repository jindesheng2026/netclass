# -*- coding: utf-8 -*-
import os, sys, csv, collections, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
rows=list(csv.reader(open(os.path.join(ROOT,'scratch','D39','D_drift_class.csv'),encoding='utf-8-sig')))[1:]
multi=[r for r in rows if r[0]=='MULTI']
def cat(p):
    parts=p.split('\\')
    for key in ['专项训练','单元测验卷','压轴题','同步练','曹老师','单元测试','专项']:
        if any(key in x for x in parts): return key
    return '其他'
cc=collections.Counter()
for r in multi:
    hits=r[5].split(' || ')
    for h in hits: cc[cat(h)]+=1
print('多副本命中目录类别:',dict(cc))
print('多副本卷数',len(multi),'副本总数',sum(len(r[5].split(' || ')) for r in multi))
for r in multi[:6]:
    print('\nrid%s 题%s'%(r[0],r[2]))
    for h in r[5].split(' || '): print('   ',h)
