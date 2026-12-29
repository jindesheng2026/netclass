# -*- coding: utf-8 -*-
import sys, json, csv, collections
sys.path.insert(0,r'E:\jin\netclass')
import db, ingest
expect=collections.Counter(); gei={}
with open(r'E:\jin\netclass\data\export\卷内重复_出池_20261214.csv','r',encoding='utf-8-sig') as f:
    rd=csv.reader(f); next(rd)
    for r in rd:
        rid=int(r[1]); expect[rid]+=1
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rids=[3130,3137,9247,9311,735892]
    for rid in rids:
        rows=c.execute("select seq,stem,options,answer,analysis,images,qtype,pickable,id from questions where resource_id=? order by seq,id",[rid]).fetchall()
        qs=[{'seq':x[0],'stem':x[1] or '','options':json.loads(x[2] or '[]'),'answer':x[3] or '','analysis':x[4] or '','images':json.loads(x[5] or '[]'),'qtype':x[6],'_pk':x[7],'_id':x[8]} for x in rows]
        kept,dn,filled=ingest._same_rid_dedupe([dict(q) for q in qs])
        print('卷%d 全题%d 去重丢%d 回填%d | 台账该卷出池%d'%(rid,len(qs),dn,filled,expect.get(rid,0)))
        # 抽查被丢的是否就是台账里出池的那些
        keptseq=set(q['seq'] for q in kept)
        lost=[q for q in qs if q['seq'] not in keptseq]
        print('   丢掉seq:',[q['seq'] for q in lost][:12],' 其中pickable=1的:',sum(1 for q in lost if q['_pk']==1))
