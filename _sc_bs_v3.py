# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== 反斜杠 + (空格=空格 / ∠ / 字母) 抽样 ===')
    pats=[r'\\ = ', u'\\\\∠', r'\\S =']
    n=0
    for qid,st,anl in c.execute("select id,stem,analysis from questions where pickable=1"):
        for f in (st,anl):
            if not f or '\\' not in f: continue
            for mm in re.finditer(u'\\\\(?:\\s?=\\s|∠|[A-Z])', f):
                i=mm.start()
                print(qid,'|',f[max(0,i-35):i+35].replace('\n','⏎'))
                n+=1; break
            if n>=12: break
        if n>=12: break
    print()
    print('=== VABC(4字母) 上下文 ===')
    n=0
    for qid,st in c.execute("select id,stem from questions where pickable=1"):
        if not st: continue
        mm=re.search(u'V[A-Z]{3}', st)
        if mm:
            i=mm.start()
            print(qid,'|',st[max(0,i-45):i+45].replace('\n','⏎'))
            n+=1
            if n>=12: break
    print('V+3字母 取样条数',n)
