# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    st=c.execute("select stem from questions where id=?",[1042560]).fetchone()[0]
print(repr(st[-260:]))
lines=st.split('\n')
rows=[l for l in lines if l.count('|')>=2]
print('rows:',len(rows))
tail=rows[-1].split('|')[-1]
print('tail repr:',repr(tail))
pat=re.compile(u'^(\\d+(?:\\.\\d+)?)[ \\u00a0]+')
print('match:',pat.match(tail))
