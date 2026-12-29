# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    st,op,an,al=c.execute("select stem,options,answer,analysis from questions where id=2185047").fetchone()
    print('--- stem 尾部原始 ---')
    print(repr(st[-420:]))
    print('--- anl 方程段原始 ---')
    i1=al.index('由题意得'); i2=al.index('∴y 与 x 的关系式')
    print(repr(al[i1:i2]))
