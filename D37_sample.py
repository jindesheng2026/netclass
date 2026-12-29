# -*- coding: utf-8 -*-
import os, csv, random, re
ROOT=r'E:\jin\netclass'
p=os.path.join(ROOT,'scratch','D37','D37_eq_lowem.csv')
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
print('总数',len(rows))
def f(x):
    try:return float(x)
    except:return 0.0
# 分层: 近方宽 3.0<=asp<4.0; 长条 asp>=4.0; seg 分布
near=[r for r in rows if 3.0<=f(r['asp'])<4.0]
long=[r for r in rows if f(r['asp'])>=4.0]
print('近方宽[3,4):',len(near),' 长条>=4:',len(long))
random.seed(11)
sn=random.sample(near,10); sl=random.sample(long,10)
out=os.path.join(ROOT,'scratch','D37','D37_sample.csv')
with open(out,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','fn','w','h','asp','seg','rk','path','stem'])
    for r in sn+sl:
        path=os.path.join(ROOT,'data','media',r['rid'],r['fn'])
        w.writerow([r['qid'],r['rid'],r['fn'],r['w'],r['h'],r['asp'],r['seg'],r['rk'],path,r['stem'][:50]])
for r in sn+sl:
    print('='*40,'#%s rid%s asp=%s seg=%s %sx%s'%(r['qid'],r['rid'],r['asp'],r['seg'],r['w'],r['h']))
    print('  ',r['stem'][:60].replace('\n',' '))
print('清单',out)
