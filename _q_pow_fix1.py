# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    st,op,al=c.execute("select stem,options,analysis from questions where id=1241647").fetchone()
    newop='["a⁵+a²=a⁷", "(a³)²=a⁵", "a³⋅a⁵=a⁸", "a⁶÷a²=a³"]'
    nal=al
    for a,b in [
        ('a5 + a² = a5 + a²','a⁵ + a² = a⁵ + a²'),
        ('()²\nB、 a³ = a6','B、(a³)² = a⁶'),
        ('a³ ⋅a5 = a8 ','a³⋅a⁵ = a⁸'),
        ('a6 ÷a² = a4','a⁶ ÷a² = a⁴'),
    ]:
        if a not in nal: print('!! 未找到:',repr(a))
        nal=nal.replace(a,b)
    print('=== q1241647 OPT before/after ===')
    print(' B:',op); print(' A:',newop)
    print('=== q1241647 ANL after ===')
    print(nal.replace('\n','|'))
    s2=c.execute("select stem from questions where id=1241652").fetchone()[0]
    n2=s2.replace('2ab2=','2ab²=')
    s3=c.execute("select stem from questions where id=1241663").fetchone()[0]
    n3=s3.replace('y=ax2+bx+c','y=ax²+bx+c')
    print('=== q1241652 ==='); print(' B:',s2[:60]); print(' A:',n2[:60])
    print('=== q1241663 ==='); print(' B:',s3[:60]); print(' A:',n3[:60])
