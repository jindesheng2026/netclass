# -*- coding: utf-8 -*-
import sys, os, re, glob
sys.path.insert(0,r'E:\jin\netclass')
import db
IMGRO=re.compile(r'【IMG:[^】]*】')
fdir=os.path.join(r'E:\jin\netclass','data','flag_formula')
rids=set()
for p in glob.glob(os.path.join(fdir,'*')):
    try:
        if open(p,encoding='utf-8').read(1)=='1': rids.add(int(os.path.basename(p)))
    except Exception: pass
print('公式卷标记数',len(rids))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    tot=0; hit=0; by=0
    for rid in list(rids):
        rows=c.execute('select stem from questions where resource_id=? and pickable=1',[rid]).fetchall() or []
        pass
    # 一次查
    rows=c.execute("select q.resource_id,q.stem from questions q where q.pickable=1 and q.resource_id in (%s)" % ','.join(str(r) for r in list(rids)[:4000])).fetchall()
    print('公式卷池内题',len(rows))
    import collections
    hitn=collections.Counter()
    for rid,st in rows:
        n=len(IMGRO.findall(st or ''))
        if 1<=n<=5:
            hitn[1]+=1
    print('其中 IMG 1~5 张',hitn[1])
