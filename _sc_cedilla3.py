# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== ÷ 又跟 cedilla ===')
    n=0
    for qid,st,anl in c.execute("select id,stem,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(anl,'anl')):
            if not f or u'\u00b8' not in f: continue
            for m in re.finditer(u'÷\\s?\u00b8', f):
                i=m.start()
                print(qid,lab,'|',repr(f[max(0,i-25):i+25].replace('\n','~')))
                n+=1
                break
            if n>=8: break
        if n>=8: break
    print('=== 两侧空格 ===')
    n=0
    for qid,st,anl in c.execute("select id,stem,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(anl,'anl')):
            if not f or u'\u00b8' not in f: continue
            for m in re.finditer(u'\\s\u00b8\\s', f):
                i=m.start()
                print(qid,lab,'|',repr(f[max(0,i-40):i+40].replace('\n','~')))
                n+=1
                break
            if n>=10: break
        if n>=10: break
    print('=== 字段只有一个 cedilla ===')
    n=0
    for qid,st,op,an,anl in c.execute("select id,stem,options,answer,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if f and re.search(u'^\\s*\u00b8\\s*$', f):
                print(qid,lab,'|',repr(f)); n+=1
        if n>=6: break
