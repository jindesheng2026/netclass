# -*- coding: utf-8 -*-
import sys, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db, ingest
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rids=[735892,733773]
    # 从台账抽 3 卷
    with open(r'E:\jin\netclass\data\export\卷内重复_出池_20261214.csv','r',encoding='utf-8-sig') as f:
        rd=csv.reader(f); head=next(rd)
        print('台账列',head)
        pick=[]
        for r in rd:
            rid=int(r[1])
            if rid not in pick: pick.append(rid)
            if len(pick)>=4: break
    print('抽到卷',pick)
    for rid in rids+pick:
        rows=c.execute("select seq,stem,options,answer,analysis,images,qtype from questions where resource_id=? and pickable=1 order by seq",[rid]).fetchall()
        if not rows: print(' 卷%d 无池内题'%rid); continue
        qs=[{'seq':x[0],'stem':x[1] or '','options':json.loads(x[2] or '[]'),'answer':x[3] or '','analysis':x[4] or '','images':json.loads(x[5] or '[]'),'qtype':x[6]} for x in rows]
        kept,dn,filled=ingest._same_rid_dedupe(qs)
        print(' 卷%d 原%d题 -> 保留%d 丢%d 回填%d'%(rid,len(qs),len(kept),dn,filled))
