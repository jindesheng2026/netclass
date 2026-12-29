# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
BAD=re.compile(u'[\\u9220-\\u933f][\\u4e00-\\u9fff]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.seq,q.stem,q.answer,q.analysis from questions q where q.resource_id=734387 and q.pickable=1").fetchall()
    hit=0
    for qid,seq,st,an,al in rows:
        ms=BAD.findall((st or '')+'|'+(an or '')+'|'+(al or ''))
        if ms: hit+=1
    print('734387 BAD题',hit,'/',len(rows))
    # GLOB 全库
    import time; t=time.time()
    g=c.execute("select count(*) from questions where pickable=1 and (stem GLOB '*[鈠-鋿]*' or answer GLOB '*[鈠-鋿]*' or analysis GLOB '*[鈠-鋿]*')").fetchone()[0]
    print('GLOB 命中题',g,'耗时%.1fs'%(time.time()-t))
