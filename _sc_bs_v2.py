# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== 反斜杠上下文抽样 ===')
    n=0
    for qid,st,anl in c.execute("select id,stem,analysis from questions where pickable=1"):
        for f,lab in ((st,'stem'),(anl,'anl')):
            if not f or '\\' not in f: continue
            for m in re.finditer(r'\\', f):
                i=m.start(); print(qid,lab,'|',f[max(0,i-30):i+30].replace('\n','⏎'))
                n+=1; break
            if n>=14: break
        if n>=14: break
    print()
    print('=== VAB 上下文抽样 ===')
    n=0
    for qid,st in c.execute("select id,stem from questions where pickable=1 and stem like '%VAB%'"):
        i=(st or '').find('VAB')
        print(qid,'|',st[max(0,i-45):i+45].replace('\n','⏎'))
        n+=1
        if n>=10: break
    print()
    print('=== VII/VSE/VIP 上下文抽样 ===')
    n=0
    for qid,st in c.execute("select id,stem from questions where pickable=1 and (stem like '%VII%' or stem like '%VSE%' or stem like '%VIP%')"):
        for pat in ('VII','VSE','VIP'):
            i=(st or '').find(pat)
            if i>=0:
                print(qid,pat,'|',st[max(0,i-45):i+45].replace('\n','⏎'))
                break
        n+=1
        if n>=6: break
