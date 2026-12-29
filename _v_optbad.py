# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db, qa
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # 找含空项的题
    cand=[]
    for qid,rid,qt,op,ans in c.execute("select id,resource_id,qtype,options,answer from questions where qtype='choice'"):
        try: o=json.loads(op or '[]')
        except: continue
        if isinstance(o,list) and any((not ('' if x is None else str(x)).strip()) for x in o):
            cand.append((qid,rid,qt,op,ans))
    print('含空项候选',len(cand))
    for qid,rid,qt,op,ans in cand[:6]:
        q={'id':qid,'resource_id':rid,'seq':0,'qtype':qt,'stem':'x','options':op,'answer':ans,'analysis':''}
        res=qa.c_opt_bad(q,{})
        print(' q%d ->'%qid, res if isinstance(res,str) else ('dict detail=%s sev=%s patch=%s'%(res['detail'],res['sev'],res['patch'])))
