# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
BAD=re.compile(u'[\\u9220-\\u92FF][\\u4e00-\\u9fff]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,q.analysis from questions q where q.pickable=1 and (q.stem like '%鈭%' or q.stem like '%鈻%' or q.analysis like '%鈭%' or q.analysis like '%鈻%' or q.answer like '%鈭%' or q.answer like '%鈻%')").fetchall()
    byrid={}
    for qid,rid,seq,st,an,al in rows:
        ms=BAD.findall((st or '')+'|'+(an or '')+'|'+(al or ''))
        if ms: byrid.setdefault(rid,[]).append((qid,seq,len(ms)))
    print('卷 / 合成字题数 / 总处数')
    for rid,v in sorted(byrid.items(), key=lambda x:-len(x[1])):
        print(' rid=%s 题 %d 处 %d'%(rid,len(v),sum(x[2] for x in v)))
    print('合计题',sum(len(v) for v in byrid.values()))
    # 单字 掳（°）在本卷其他题
    n=c.execute("select count(*) from questions where resource_id=734387 and pickable=1 and (stem like '%掳%' or analysis like '%掳%' or answer like '%掳%')").fetchone()[0]
    print('734387 含 掳 池内题',n)
