# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
SUP=re.compile(r'(?<=[a-zA-Z])[0-9](?![0-9])')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    qs=c.execute("select id,seq,stem,answer,pickable from questions where resource_id=735578 order by seq").fetchall()
print('卷735578 题',len(qs))
for qid,seq,st,an,pk in qs:
    hits=SUP.findall(st or '')
    if hits:
        print('seq=%s pickable=%s 指数样数字%s | %s'%(seq,pk,set(hits),(st or '')[:70].replace('\n',' ')))
