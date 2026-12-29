# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
A=re.compile(u'【答案】'); P=re.compile(u'【解析】|【详解】|【解答】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n=0; shown=0; zeros=[]
    for qid,ans,anl,st in c.execute("select id,answer,analysis,stem from questions where pickable=1"):
        if not ans: continue
        ma=A.search(ans); mp=P.search(ans)
        if not (ma and mp and ma.start()<mp.start()): continue
        if (anl or '').strip(): continue
        n+=1
        na=ans[ma.end():mp.start()].strip(); np_=ans[mp.start():].strip()
        if not na:
            zeros.append((qid,repr(ans[:90])))
            continue
        if shown<12:
            print('#%d  答案[%d字]: %s'%(qid,len(na),na[:70].replace(chr(10),'~')))
            print('     解析[%d字]: %s'%(len(np_),np_[:70].replace(chr(10),'~')))
            shown+=1
    print()
    print('=== 答案空的 17 题 ===')
    for x in zeros: print('  ',x[0],x[1])
    print('总可拆',n)
