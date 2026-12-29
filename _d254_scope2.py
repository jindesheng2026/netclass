# -*- coding: utf-8 -*-
import sys, os, re, glob
sys.path.insert(0,r'E:\jin\netclass')
import db
IMGRO=re.compile(r'【IMG:[^】]*】')
fdir=r'E:\jin\netclass\data\flag_formula'
rids=[]
for p in glob.glob(os.path.join(fdir,'*')):
    try:
        if open(p,encoding='utf-8').read(1)=='1': rids.append(int(os.path.basename(p)))
    except Exception: pass
print('公式卷标记数',len(rids))
samp=rids[:400]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    tot=0; lo=0; hi=0
    for rid in samp:
        rows=c.execute('select stem from questions where resource_id=? and pickable=1',[rid]).fetchall()
        for (st,) in rows:
            n=len(IMGRO.findall(st or ''))
            tot+=1
            if 0<n<=5: lo+=1
            if n>=6: hi+=1
    print('抽样卷',len(samp),'题',tot,'IMG 1~5 张',lo,'>=6 张',hi)
