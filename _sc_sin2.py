# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,answer,analysis from questions where pickable=1 and (stem like '%sin2%' or stem like '%cos2%' or stem like '%tan2%')").fetchall()
    print('=== sin2大写/希腊 命中题（前12）===')
    n=0
    for qid,st,an,al in rows:
        t=(st or '')+' '+(an or '')+' '+(al or '')
        if re.search(r'(sin|cos|tan)2[αβAB]',t):
            n+=1
            if n<=12:
                m=re.search(r'.{0,40}(sin|cos|tan)2[αβAB].{0,50}',t.replace('\n','\\n'))
                print(' ',qid,'|',m.group(0) if m else '')
    print('合计',n)
    print('=== sin2/cos2/tan2 角度型 前14 ===')
    k=0
    for qid,st,an,al in rows:
        t=((st or '')+(an or '')+(al or ''))
        for m in re.finditer(r'(sin|cos|tan)2(30|45|60|90)°',t):
            k+=1
            if k<=14: print(' ',qid,m.group(0),'| 上下文:',t[max(0,m.start()-25):m.end()+20].replace('\n','\\n'))
