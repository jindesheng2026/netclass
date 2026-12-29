# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    r=c.execute("select analysis,images from questions where id=1678587").fetchone()
al=r[0]
i=al.find('D.')
print('D段:',al[i:i+400])
print()
print('images:',r[1])
