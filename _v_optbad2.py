# -*- coding: utf-8 -*-
import sys, json, sqlite3
sys.path.insert(0,r'E:\jin\netclass')
import db, qa
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n=0
    for qid,qt,op in c.execute("select id,qtype,options from questions where pickable=1 and qtype='choice'"):
        try: o=json.loads(op or '[]')
        except: continue
        if isinstance(o,list) and any((not ('' if x is None else str(x)).strip()) for x in o): n+=1
    print('池内 choice 含空项（应为0）',n)
    rid=c.execute('select resource_id from questions where id=12887').fetchone()[0]
    print('测试卷 rid',rid)
    f=qa.audit(c,rid)
    ob=[x for x in f if x['flag']=='opt_bad']
    print('audit 该卷 findings',len(f),'其中 opt_bad',len(ob))
    for x in ob[:5]: print('  q%d sev%d %s patch=%s'%(x['qid'],x['sev'],x['detail'],x['patch']))
