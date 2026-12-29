# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
OK=re.compile(u'【IMG:([^】\\n]{1,160})】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ext=Counter(); n=0
    for st,op,an,anl in c.execute("select stem,options,answer,analysis from questions where pickable=1"):
        for f in (st,op,an,anl):
            if not f or 'IMG' not in f: continue
            for fn in OK.findall(f):
                n+=1
                m=re.search(u'(\\.[a-z]{2,4})$', fn, re.I)
                ext[m.group(1).lower() if m else '(无扩展名)']+=1
    print('完整标记',n,'后缀分布:',ext.most_common(10))
