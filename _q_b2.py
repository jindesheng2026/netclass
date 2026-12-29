# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (3,7,9):
        r=c.execute("select seq,stem,answer,substr(analysis,1,90) from questions where id=?",[qid]).fetchone()
        print('23565 q',qid,'s',r[0],'|',(r[1] or '').replace('\n','⏎')[:80],'| ans',(r[2] or '')[:30])
    r=c.execute("select seq,stem,answer,length(analysis) from questions where resource_id=734803 and seq=39").fetchone()
    print('734803 s39 |',(r[1] or '').replace('\n','⏎')[:110],'| ans',(r[2] or '')[:30],'| len',r[3])
    print()
    print('=== B族 1,669 抽样 14（标记位置/尾部内容）===')
    NEXT=re.compile(r'(【变式|【例|【练习|【针对训练|（20\d\d·|\(20\d\d·)')
    rows=c.execute("select id,resource_id,seq,length(analysis),analysis from questions where pickable=1 and length(analysis)>0").fetchall()
    n=0
    for qid,rid,seq,L,al in rows:
        m=NEXT.search(al or '')
        if not m or m.start()<40: continue
        tail=al[m.start():]
        print(' q%-8d rid%-7d s%-4d pos %d/%d tail=%s'%(qid,rid,seq,m.start(),L,tail[:95].replace('\n','⏎')))
        n+=1
        if n>=14: break
