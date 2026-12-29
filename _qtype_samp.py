# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
LET=re.compile(r'^[ABCD]$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.answer,q.stem,q.options,q.analysis from questions q where q.pickable=1 and q.qtype in ('solve','fill')").fetchall()
    A=[];B=[];C=[]
    for qid,rid,seq,qt,an,st,op,al in rows:
        a=re.sub(u'[\\s\\u3000]','',an or '').strip('.。')
        if not LET.match(a): continue
        st=st or ''; op=(op or '').strip()
        if re.search(u'[ABCD]\\s*[.．、]', st): A.append((qid,rid,seq,st,a,al or ''))
        elif op not in ('','[]'): B.append((qid,rid,seq,st,a,op))
        else: C.append((qid,rid,seq,st,a,al or ''))
    print('A 题干内嵌选项 %d | B options 有值 %d | C 都没有 %d'%(len(A),len(B),len(C)))
    print('--- A 抽 3 ---')
    for x in A[:3]: print(' ',x[0],x[4],'|',re.sub(r'\s+',' ',x[3])[:110])
    print('--- B 抽 3 ---')
    for x in B[:3]: print(' ',x[0],x[4],'| opt=',re.sub(r'\s+',' ',x[5])[:50],'|',re.sub(r'\s+',' ',x[3])[:80])
    print('--- C 抽 6 ---')
    for x in C[:6]: print(' ',x[0],x[4],'|',re.sub(r'\s+',' ',x[3])[:90],'|| 解析:',re.sub(r'\s+',' ',x[5])[:60])
