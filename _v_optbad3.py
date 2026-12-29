# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,qt,op,ob,pk in c.execute("select id,qtype,options,opts_bad,pickable from questions where options is not null and options not in ('','[]')"):
        try: o=json.loads(op)
        except: continue
        if not isinstance(o,list): continue
        if any((not ('' if x is None else str(x)).strip()) for x in o):
            rows.append((qid,qt,ob,pk))
    print('含空项（options非空）全部',len(rows))
    print('  choice',len([x for x in rows if x[1]=='choice']),' 非choice',len([x for x in rows if x[1]!='choice']))
    print('  opts_bad已=1',len([x for x in rows if x[2]==1]),'  pickable=1 的',len([x for x in rows if x[3]==1]))
from collections import Counter
print('非choice题型',Counter(x[1] for x in rows if x[1]!='choice'))
