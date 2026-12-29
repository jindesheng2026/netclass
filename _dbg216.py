# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    st=c.execute("select stem from questions where id=?",[2169382]).fetchone()[0]
    for i,l in enumerate(st.split('\n')):
        print(i, repr(l[:260]))
    print()
    st2=c.execute("select stem from _tab7_bak where id=?",[2169382]).fetchone()[0]
    print('BEFORE:')
    for i,l in enumerate(st2.split('\n')):
        print(i, repr(l[:260]))
