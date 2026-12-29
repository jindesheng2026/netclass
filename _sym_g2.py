# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
BAD=re.compile(u'[\\u9200-\\u93ff][\\u4e00-\\u9fff]')
for ch in u'鈯鈮鈭鈻錒':
    print(ch, hex(ord(ch)))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,q.analysis,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1 and (q.stem GLOB '*[鈠-鋿]*' or q.answer GLOB '*[鈠-鋿]*' or q.analysis GLOB '*[鈠-鋿]*')").fetchall()
    print('GLOB题',len(rows))
    by={}; cnt=0
    for qid,rid,seq,st,an,al,name in rows:
        ms=BAD.findall((st or '')+'|'+(an or '')+'|'+(al or ''))
        if ms:
            cnt+=1; by.setdefault(rid,[]).append((qid,seq,len(ms)))
    print('真合成字题',cnt,'卷',len(by))
    for rid,v in sorted(by.items(), key=lambda x:-len(x[1]))[:15]:
        print(' rid=%s 题%d'%(rid,len(v)))
