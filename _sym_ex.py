# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
BAD=re.compile(u'[\\u922d\\u923b\\u922f\\u922e]')   # 鈭 鈻 鈯 鈮
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,q.analysis,r.name,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and (q.stem GLOB '*[鈭鈻鈯鈮]*' or q.answer GLOB '*[鈭鈻鈯鈮]*' or q.analysis GLOB '*[鈭鈻鈯鈮]*')").fetchall()
    print('精确命中题',len(rows))
    by=collections.Counter(); byrid=collections.Counter()
    for qid,rid,seq,st,an,al,name,subj in rows:
        ms=BAD.findall((st or '')+'|'+(an or '')+'|'+(al or ''))
        byrid[rid]+=1; by[''.join(ms)]=0
        for m in BAD.finditer((st or '')+'|'+(an or '')+'|'+(al or '')): pass
    print('卷数',len(byrid))
    for rid,n in byrid.most_common(10):
        nm=c.execute('select name,subject from resources where id=?',[rid]).fetchone()
        print('  rid=%s 题%d %s %s'%(rid,n,nm[0],nm[1]))
    # 学科分布
    subs=collections.Counter()
    for qid,rid,seq,st,an,al,name,subj in rows: subs[subj]+=1
    print('学科',subs.most_common())
