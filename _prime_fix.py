# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u"\\^\u2019|\\^'|\\^\\u2018")
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,answer,analysis,pickable from questions where pickable=1").fetchall()
    hit=[r for r in rows if PAT.search((r[1] or '')+(r[2] or '')+(r[3] or ''))]
    print('待修',len(hit))
    c.execute('drop table if exists _prime_bak')
    c.execute('create table _prime_bak(id integer primary key,stem text,answer text,analysis text)')
    n=0
    for qid,st,an,al,pk in hit:
        c.execute('insert or ignore into _prime_bak values(?,?,?,?)',[qid,st,an,al])
        ns=PAT.sub(u'\u2032',st or '') if st else st
        na=PAT.sub(u'\u2032',an or '') if an else an
        nl=PAT.sub(u'\u2032',al or '') if al else al
        c.execute('update questions set stem=?,answer=?,analysis=? where id=?',[ns,na,nl,qid]); n+=1
    c.commit()
    print('已修',n,'条')
    print('样例 1713928:',repr(c.execute('select substr(stem,1,120) from questions where id=1713928').fetchone()[0]))
