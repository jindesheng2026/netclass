# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n=0
    for qid,qt,op,ans,st in c.execute("select id,qtype,options,answer,substr(stem,1,40) from questions where pickable=1"):
        try: o=json.loads(op or '[]')
        except: continue
        if not isinstance(o,list) or not o: continue
        if any((not ('' if x is None else str(x)).strip()) for x in o):
            n+=1
            print('q%d %s ans=%s stem=%s'%(qid,qt,(ans or '')[:12],(st or '').replace('\n','⏎')))
            print('   opts:',str(o)[:150])
    print('池内含空项合计',n)
