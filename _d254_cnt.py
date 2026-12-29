# -*- coding: utf-8 -*-
import sys, time, os, glob
sys.path.insert(0,r'E:\jin\netclass')
import db
t=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    d="(length(stem)-length(replace(stem,'【IMG:','')))/5"
    q="select count(*) from questions where pickable=1 and %s between 1 and 5" % d
    lo=c.execute(q).fetchone()[0]
    hi=c.execute("select count(*) from questions where pickable=1 and %s >=6" % d).fetchone()[0]
    zero=c.execute("select count(*) from questions where pickable=1 and %s = 0" % d).fetchone()[0]
    tot=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    print('池内题 %d | 无图 %d | 图1~5 %d | 图>=6 %d'%(tot,zero,lo,hi),'耗时%.1f'%(time.time()-t))
    fdir=r'E:\jin\netclass\data\flag_formula'
    n=sum(1 for p in glob.glob(os.path.join(fdir,'*')) if open(p,encoding='utf-8').read(1)=='1')
    print('公式卷',n,'总卷',c.execute('select count(*) from resources').fetchone()[0])
