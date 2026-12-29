# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
BAD=re.compile(u'[\\u9220-\\u92FF][\\u4e00-\\u9fff]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ex=collections.defaultdict(list)
    for qid,rid,st,an,al in c.execute("select id,resource_id,stem,answer,analysis from questions where pickable=1 and (stem like '%鈭%' or analysis like '%鈭%' or answer like '%鈭%' or stem like '%鈻%' or analysis like '%鈻%' or stem like '%鈯%' or stem like '%鈮%')").fetchall():
        blob=(st or '')+' || '+(an or '')+' || '+(al or '')
        for m in BAD.finditer(blob):
            ex[m.group(0)].append(blob[max(0,m.start()-22):m.end()+18].replace('\n',' '))
    print('合成字种类',len(ex))
    for k,v in sorted(ex.items(), key=lambda x:-len(x[1])):
        print('###',k,'(%d) rid范围'%len(v))
        for s in v[:2]: print('    ',s)
