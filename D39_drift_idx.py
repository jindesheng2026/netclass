# -*- coding: utf-8 -*-
import os, sys, sqlite3, csv, json, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
base=r'D:\资料库'
# 一次 walk 建 basename 索引
idx=collections.defaultdict(list)
for dp,_,fns in os.walk(base):
    for f in fns:
        idx[f].append(os.path.join(dp,f))
print('索引文件数',sum(len(v) for v in idx.values()))

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
miss=list(csv.reader(open(os.path.join(ROOT,'scratch','D39','D_dlock_missing.csv'),encoding='utf-8-sig')))[1:]
uniq=[]; multi=[]; none=[]
for rid,path,c,ans in miss:
    fn=path.rsplit('\\',1)[-1]
    h=idx.get(fn,[])
    if len(h)==1: uniq.append((rid,path,int(c),int(ans),h[0]))
    elif len(h)>1: multi.append((rid,path,int(c),int(ans),h))
    else: none.append((rid,path,int(c),int(ans)))
print('唯一命中',len(uniq),'多副本',len(multi),'未命中',len(none))
os.makedirs(os.path.join(ROOT,'scratch','D39'),exist_ok=True)
with open(os.path.join(ROOT,'scratch','D39','D_drift_class.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['bucket','rid','qcount','with_ans','registered','hit'])
    for b,rows in (('UNIQ',uniq),('MULTI',multi),('NONE',none)):
        for r in rows:
            if b=='NONE':
                hit=''; rid,path,c,ans=r
            else:
                rid,path,c,ans,hh=r; hit=' || '.join(hh if isinstance(hh,list) else [hh])
            w.writerow([b,rid,c,ans,path,hit])
for r in none[:10]: print('  未命中 rid%s 题%s | %s'%(r[0],r[2],r[1][-50:]))
con.close()
