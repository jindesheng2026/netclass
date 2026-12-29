# -*- coding: utf-8 -*-
import os, csv, collections
ROOT=r'E:\jin\netclass'
rows=list(csv.DictReader(open(os.path.join(ROOT,'scratch','D37','D37_eq_lowem.csv'),encoding='utf-8-sig')))
def f(x):
    try:return float(x)
    except:return 0
# 按 h 分层
bands=collections.Counter()
for r in rows:
    h=f(r['h']); asp=f(r['asp'])
    if h<=35: bands['h<=35(单行公式条嫌疑)']+=1
    elif h<=60: bands['h36-60(数轴/短示意)']+=1
    elif h<=90: bands['h61-90(装置/折叠示意嫌疑)']+=1
    else: bands['h>90']+=1
for k,v in bands.items(): print(k,v)
# h61-90 且 asp[3,4] 近方宽: 多子图装置/折叠示意主候选
cand=[r for r in rows if 61<=f(r['h'])<=90 and 3.0<=f(r['asp'])<4.0]
print('近方宽 h61-90 候选:',len(cand))
with open(os.path.join(ROOT,'scratch','D37','D37_near_wide_cand.csv'),'w',encoding='utf-8-sig',newline='') as o:
    w=csv.writer(o); w.writerow(['qid','rid','fn','w','h','asp','seg','stem'])
    for r in cand: w.writerow([r['qid'],r['rid'],r['fn'],r['w'],r['h'],r['asp'],r['seg'],r['stem'][:50]])
