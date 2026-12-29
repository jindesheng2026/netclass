# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0,r'E:\jin\netclass')
import db

def fix(s):
    if not s: return s
    s=re.sub(u'x1([﹣+\\-])x²', u'x₁\\1x₂', s)
    s=re.sub(u'x²([﹣+\\-])x1', u'x₂\\1x₁', s)
    s=re.sub(u'x1(?=[＝=，,；;\\s])', u'x₁', s)
    s=re.sub(u'(?<![0-9A-Za-z])x²＝(?=[﹣\\-]?[0-9√【])', u'x₂＝', s)
    s=re.sub(u'(?<![0-9A-Za-z])x²=(?=[﹣\\-]?[0-9√【])', u'x₂=', s)
    return s

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,options from questions where pickable=1
        and (options like '%x1＝%' or options like '%x1=%' or options like '%x1﹣%' or options like '%x1-%')""").fetchall()
    print('候选',len(rows))
    n=0; changed=0; samples=[]
    for qid,op in rows:
        if not op: continue
        try: arr=json.loads(op)
        except Exception: arr=None
        if not isinstance(arr,list): continue
        new=[fix(x) if isinstance(x,str) else x for x in arr]
        if new!=arr:
            changed+=1
            if len(samples)<12: samples.append((qid,arr,new))
        n+=1
    print('可解析',n,'将变化',changed)
    for qid,a,b in samples:
        print('==',qid)
        for x,y in zip(a,b):
            if x!=y: print('   -',x); print('   +',y)
