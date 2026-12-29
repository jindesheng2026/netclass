# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    st=c.execute("select stem,options,answer,analysis from questions where id=?",[1729851]).fetchone()
    print('STEM:',st[0])
    print('OPT :',json.loads(st[1]))
    print('ANS :',st[2])
    print()
    print('ANALYSIS head 400:'); print(st[3][:400])
