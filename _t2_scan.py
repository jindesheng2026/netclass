# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # 本卷其他上标样
    rows=c.execute("select id,seq,substr(analysis,1,120) from questions where resource_id=734907 and analysis like '%t2%'").fetchall()
    print('本卷 t2 命中',len(rows))
    for r in rows[:8]: print(' ',r[0],r[1],repr(r[2]))
    # 全库：解析里 数字+t2 后紧跟运算符
    pat=re.compile(u'[0-9]t2(＋|\\+|-|－|;|；|，)')
    n=0; samp=[]
    for qid,rid,an in c.execute("select id,resource_id,analysis from questions where pickable=1 and analysis like '%t2%'").fetchall():
        if an and pat.search(an):
            n+=1
            if len(samp)<6: samp.append((qid,rid,an[:110]))
    print('全库 数字+t2+运算符:',n)
    for s in samp: print('  ',s[0],s[1],repr(s[2]))
