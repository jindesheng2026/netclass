# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
END=u'。．.！!？?；;：:）)」』】>…～-'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n=0; rows=[]; tails=Counter()
    for qid,anl in c.execute("select id,analysis from questions where pickable=1 and length(coalesce(analysis,''))>=20"):
        s=anl.rstrip()
        if not s: continue
        if s[-1] in END: continue
        n+=1
        rows.append((qid,s))
        tails[s[-6:]]+=1
        if len(rows)<=10:
            print('#%d 末25: %s'%(qid,s[-25:].replace(chr(10),'~')),'| 末20含换行?',chr(10) in s[-6:])
    print()
    print('解析末尾无标点',n,'题')
    print('末尾6字 top15:',tails.most_common(15))
