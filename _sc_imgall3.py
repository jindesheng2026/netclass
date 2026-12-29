# -*- coding: utf-8 -*-
import sys, re, os, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:([^】]*)】')
HAN=re.compile(r'[\u4e00-\u9fff]')
MED=r'E:\jin\netclass\data\media'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute("select stem from questions where id=176401").fetchone()
    print('q176401 stem:',r[0][:200])
    print()
    rows=c.execute("select id,resource_id,seq,analysis from questions where pickable=1").fetchall()
    n=0; allok=0; bad=[]
    for qid,rid,seq,al in rows:
        a=al or ''
        fns=IMG.findall(a)
        if len(fns)<5 or len(HAN.findall(a))>30: continue
        n+=1
        d=os.path.join(MED,str(rid))
        miss=[f for f in fns if not os.path.exists(os.path.join(d,f))]
        if not miss: allok+=1
        else: bad.append((qid,rid,seq,len(fns),len(miss),miss[:2]))
    print('解析全图（IMG>=5 且汉字<=30）',n,'| 图全在',allok,'| 有缺失',len(bad))
    for x in bad[:10]: print('  q%d rid%d s%d 图%d 缺%d %s'%x)
