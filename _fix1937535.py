# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
RI=re.compile(r'(?<!第)(?<!本)(?<!下)(?<!上)(?<!每)\s*页\s*')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    r=c.execute('select stem,analysis from questions where id=1937535').fetchone()
    st,an=r[0],r[1]
    nst=RI.sub(' ',st)
    c.execute('update questions set stem=?,analysis=? where id=?',[nst,RI.sub(' ',an),1937535]); c.commit()
    print('修后:',repr(nst[-90:]))
    print('池内',c.execute('select sum(pickable) from questions').fetchone()[0])
