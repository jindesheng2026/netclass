# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
END=u'。．.！!？?；;：:）)」』】>…～-'
HANG=re.compile(u'(综上所述|因此|所以|故|可得|从而|进而|进而得|继而得)[，,、]?$|(得|则|即|又|且|设|令|由|若|是|的|为|有|中|解|证|求|答)[，,、]?$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    hang=[]; tailn=Counter()
    for qid,anl in c.execute("select id,analysis from questions q where q.pickable=1 and length(coalesce(analysis,''))>=20"):
        s=anl.rstrip()
        if not s: continue
        if s[-1] in END: continue
        if chr(10) in s[-3:] or s.endswith(u'页'): continue
        if HANG.search(s):
            hang.append((qid,s[-40:]))
            tailn[s[-3:]]+=1
    print('末尾悬垂（未完成）',len(hang),'题')
    print('末3字 top12:',tailn.most_common(12))
    print()
    for x in hang[:12]: print('#%d %s'%(x[0],x[1].replace(chr(10),'~')))
